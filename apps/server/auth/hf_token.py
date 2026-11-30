"""The Hugging Face token a user saves in Settings (ADR 0002): what the Hub's
``whoami`` says of it, and its re-checks, before a publication and once a day.

Users no longer sign in with a token: they sign in with a provider (SSO), and
the token is only their publishing credential, stored encrypted as their
``hf_token`` secret. It is never logged nor echoed in a message.
"""

import logging
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Callable, Dict, List, Optional

from server.models.user import AuthProvider, User
from server.services import audit

logger = logging.getLogger(__name__)


class TokenRejected(Exception):
    """The Hub rejected the token (401/403): revoked, or never valid."""


class HubUnavailable(Exception):
    """The Hub didn't answer (network error, 5xx, timeout): nobody is refused."""


@dataclass(frozen=True)
class TokenInfo:
    """What a ``whoami`` answer says about a token, the parts the app uses."""

    hf_id: str
    username: str
    email: Optional[str]
    email_verified: bool
    avatar_url: Optional[str]
    orgs: List[str]
    role: str  # "read", "write" or "fineGrained"
    can_write: bool
    # The orgs a fine-grained token can't write to (a warning, not a refusal).
    orgs_without_write: List[str]


def _fetch_whoami(token: str) -> Dict[str, Any]:
    """``whoami`` on the Hub. 401 → :class:`TokenRejected`, else
    :class:`HubUnavailable` for anything the Hub didn't answer."""
    import httpx
    from huggingface_hub import HfApi
    from huggingface_hub.errors import HfHubHTTPError

    try:
        return HfApi(token=token).whoami()
    except HfHubHTTPError as exc:
        status = getattr(getattr(exc, "response", None), "status_code", None)
        if status in (401, 403):
            raise TokenRejected() from None
        raise HubUnavailable() from None
    except (httpx.HTTPError, OSError):
        raise HubUnavailable() from None


# The Hub call, replaced in tests by recorded answers (tests/fixtures/hf_whoami).
whoami_fetcher: Callable[[str], Dict[str, Any]] = _fetch_whoami


def _scoped_writes(access: Dict[str, Any]) -> Dict[str, bool]:
    """For a fine-grained token: whether it may write repos, per entity name."""
    fine = access.get("fineGrained") or {}
    writes: Dict[str, bool] = {}
    for scope in fine.get("scoped") or []:
        entity = scope.get("entity") or {}
        name = entity.get("name")
        if name:
            writes[name] = "repo.write" in (scope.get("permissions") or [])
    return writes


def token_info(who: Dict[str, Any]) -> TokenInfo:
    """Read a ``whoami`` answer (the shapes are in tests/fixtures/hf_whoami)."""
    access = (who.get("auth") or {}).get("accessToken") or {}
    role = access.get("role") or ""
    username = who.get("name") or ""
    orgs = [o.get("name") for o in who.get("orgs") or [] if o.get("name")]
    if role == "fineGrained":
        writes = _scoped_writes(access)
        global_perms = (access.get("fineGrained") or {}).get("global") or []
        can_write = writes.get(username, False) or "repo.write" in global_perms
        without = [o for o in orgs if not writes.get(o, False)]
    else:
        can_write = role == "write"
        without = [] if can_write else orgs
    return TokenInfo(
        hf_id=str(who.get("id") or ""),
        username=username,
        email=who.get("email") or None,
        email_verified=bool(who.get("emailVerified")),
        avatar_url=who.get("avatarUrl") or None,
        orgs=orgs,
        role=role,
        can_write=can_write,
        orgs_without_write=without,
    )


def _now() -> datetime:
    return datetime.now(timezone.utc)


# --- re-checking stored tokens (before a publication, and once a day) --------

TOKEN_OK = "ok"  # noqa: S105 — states, not values
TOKEN_REVOKED = "revoked"  # noqa: S105
TOKEN_READ_ONLY = "read_only"  # noqa: S105
TOKEN_HUB_UNAVAILABLE = "hub_unavailable"  # noqa: S105
# The states that lock the account out (sessions end, schedules wait).
UNUSABLE_STATES = (TOKEN_REVOKED, TOKEN_READ_ONLY)

# A check is reused this long for the same token (keyed by its hash).
CHECK_CACHE_SECONDS = 600.0
# The daily sweep: tokens unchecked for this long, at most this many a sweep.
RECHECK_AFTER_SECONDS = 24 * 3600
RECHECK_BATCH = 50

_checks: Dict[str, tuple[float, str]] = {}


def clear_check_cache() -> None:
    _checks.clear()


def token_state(token: str) -> str:
    """What the Hub says of ``token`` now: ok, revoked, read_only, or
    hub_unavailable (a Hub outage, which never locks anybody out)."""
    import hashlib
    import time

    key = hashlib.sha256(token.encode()).hexdigest()
    cached = _checks.get(key)
    now = time.monotonic()
    if cached and now - cached[0] < CHECK_CACHE_SECONDS:
        return cached[1]
    try:
        info = token_info(whoami_fetcher(token))
    except TokenRejected:
        state = TOKEN_REVOKED
    except HubUnavailable:
        return TOKEN_HUB_UNAVAILABLE  # not cached: ask again next time
    else:
        state = TOKEN_OK if info.can_write else TOKEN_READ_ONLY
    _checks[key] = (now, state)
    return state


def _record_state(user_id: str, state: str) -> None:
    """Keep the check on the user's secret; an unusable token ends the
    sessions of an account that signs in with it (the HF users)."""
    from server.core.database import get_scoped_db
    from server.services import user_secrets
    from server.services.auth import end_all_sessions
    from server.services.credentials import HF_TOKEN

    previous = user_secrets.record_check(user_id, HF_TOKEN, state)
    if state not in UNUSABLE_STATES or previous == state:
        return
    with get_scoped_db() as db:
        user = db.get(User, user_id)
        if user is None:
            return
        audit.record(db, "user.hf_token_invalid", target=user, detail={"state": state})
        if user.provider == AuthProvider.HF:
            end_all_sessions(db, user)
    logger.warning("Hugging Face token of user %s is %s", user_id, state)


def check_stored_token(user_id: str) -> Optional[str]:
    """Check ``user_id``'s stored Hugging Face token and record the result.
    None when they have none."""
    from server.services import user_secrets
    from server.services.credentials import HF_TOKEN

    token = user_secrets.load_credentials(user_id).secret(HF_TOKEN)
    if not token:
        return None
    state = token_state(token)
    if state != TOKEN_HUB_UNAVAILABLE:
        _record_state(user_id, state)
    return state


class TokenUnusable(Exception):
    """The token can't publish any more: revoked, or downgraded to read."""


def ensure_can_publish(creds: Any) -> None:
    """Before a publication: refuse a token the Hub rejects or that lost write
    access (and record it), before anything is written. A Hub outage lets the
    publication try, and fail on its own if it must."""
    from server.services.credentials import HF_TOKEN

    token = creds.secret(HF_TOKEN)
    if not token:
        return
    state = token_state(token)
    if creds.user_id and state != TOKEN_HUB_UNAVAILABLE:
        _record_state(creds.user_id, state)
    if state == TOKEN_REVOKED:
        raise TokenUnusable("Hugging Face rejected your token: replace it in Settings.")
    if state == TOKEN_READ_ONLY:
        raise TokenUnusable(
            "Your Hugging Face token can no longer write: replace it in Settings "
            "with a write token."
        )


def recheck_stale_tokens(now: Optional[datetime] = None) -> int:
    """The worker's daily sweep: check the stored HF tokens not checked for a
    day, a batch at a time (oldest first). Returns how many were checked."""
    from datetime import timedelta

    from sqlalchemy import or_, select

    from server.core.database import get_scoped_db
    from server.models.user_secret import UserSecret
    from server.services.credentials import HF_TOKEN

    now = now or _now()
    cutoff = (now - timedelta(seconds=RECHECK_AFTER_SECONDS)).replace(tzinfo=None)
    with get_scoped_db() as db:
        user_ids = list(
            db.scalars(
                select(UserSecret.user_id)
                .where(
                    UserSecret.kind == HF_TOKEN,
                    or_(
                        UserSecret.last_checked_at.is_(None),
                        UserSecret.last_checked_at < cutoff,
                    ),
                )
                .order_by(UserSecret.last_checked_at.asc().nulls_first())
                .limit(RECHECK_BATCH)
            )
        )
    checked = 0
    for user_id in user_ids:
        try:
            if check_stored_token(user_id) not in (None, TOKEN_HUB_UNAVAILABLE):
                checked += 1
        except Exception:  # noqa: BLE001 — one account's failure stops no other
            logger.exception("Hugging Face token check of user %s failed", user_id)
    return checked
