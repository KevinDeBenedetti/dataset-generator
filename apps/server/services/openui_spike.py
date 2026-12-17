"""PROTOTYPE (#426, branch spike/openui, never merged): one OpenUI answer
streamed through LiteLLM with one read tool run server-side.

The question it answers: can FastAPI keep the model call, the tool loop and
the stream while Next owns the OpenUI library, prompt and parser (ADR 0008)?

Where things cross the app boundary:

- The tool specs are defined here and exported to
  ``apps/next/openui-spike/tools.json`` (``python -m
  server.services.openui_spike``), the way ``openapi.json`` crosses today.
- Next's ``generate-prompt.ts`` reads that file, builds the OpenUI system
  prompts and writes them to ``apps/server/openui_spike/system_prompt.<variant>.txt``,
  which this module reads: the server container mounts ``apps/server`` only.

The stream is Server-Sent Events, one JSON object per ``data:`` line:
``{"type": "text", "round", "delta"}``, ``{"type": "tool", "name", "arguments",
"result_chars", "error"?}``, ``{"type": "usage", ...}``, ``{"type": "done",
"rounds", "model"}`` or ``{"type": "error", "message"}``.
"""

import asyncio
import json
import logging
import sys
from pathlib import Path
from typing import Any, AsyncIterator, Dict, List, Optional

from server.services import hub
from server.services.credentials import Credentials
from server.services.model_defaults import resolve_model
from server.services.providers.base import ProviderError, parse_ref
from server.services.providers.openai import OpenAIProvider
from server.services.providers.registry import get_provider

logger = logging.getLogger(__name__)

PROMPT_DIR = Path(__file__).resolve().parent.parent / "openui_spike"
# system_prompt.<variant>.txt, written by apps/next/openui-spike/generate-prompt.ts.
VARIANTS = ("query", "server")

# Rounds of model call → tool → model call before the loop gives up.
MAX_ROUNDS = 4
# What one tool result may weigh in the conversation (characters).
MAX_TOOL_RESULT_CHARS = 12_000
MAX_TOKENS = 4000

LIST_DATASETS = "list_my_hub_datasets"

# The one tool, as the model sees it (OpenAI function calling) and as Next's
# prompt names it (OpenUI ToolSpec: input + output schema).
TOOLS: List[Dict[str, Any]] = [
    {
        "name": LIST_DATASETS,
        "description": (
            "List the signed-in user's Hugging Face Hub datasets (private ones "
            "included), most recently updated first."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "author": {
                    "type": "string",
                    "description": "One of the user's namespaces; default: their own",
                }
            },
            "additionalProperties": False,
        },
        "outputSchema": {
            "type": "object",
            "properties": {
                "namespace": {"type": "string"},
                "total": {"type": "integer"},
                "datasets": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "id": {"type": "string"},
                            "url": {"type": "string"},
                            "author": {"type": ["string", "null"]},
                            "private": {"type": "boolean"},
                            "gated": {"type": ["string", "boolean"]},
                            "downloads": {"type": ["integer", "null"]},
                            "likes": {"type": ["integer", "null"]},
                            "tags": {"type": "array", "items": {"type": "string"}},
                            "description": {"type": ["string", "null"]},
                            "created_at": {"type": ["string", "null"]},
                            "last_modified": {"type": ["string", "null"]},
                        },
                    },
                },
            },
        },
        "annotations": {"readOnlyHint": True},
    }
]

# The fields of a dataset row the model gets: the outputSchema's, so the
# server tool and the browser's Query() see the same columns.
_ROW_FIELDS = tuple(
    TOOLS[0]["outputSchema"]["properties"]["datasets"]["items"]["properties"]
)


def openai_tools() -> List[Dict[str, Any]]:
    return [
        {
            "type": "function",
            "function": {
                "name": t["name"],
                "description": t["description"],
                "parameters": t["inputSchema"],
            },
        }
        for t in TOOLS
    ]


def load_system_prompt(variant: str) -> str:
    if variant not in VARIANTS:
        raise ValueError(f"unknown prompt variant {variant}")
    path = PROMPT_DIR / f"system_prompt.{variant}.txt"
    try:
        return path.read_text(encoding="utf-8")
    except FileNotFoundError:
        raise ProviderError(
            f"{path.name} is missing: run `bun run openui-spike:prompt` in apps/next"
        ) from None


def _list_datasets(creds: Credentials, args: Dict[str, Any]) -> Dict[str, Any]:
    author = args.get("author") or None
    listing = hub.list_datasets(creds, author)
    rows = [{k: d.get(k) for k in _ROW_FIELDS} for d in listing["datasets"]]
    return {
        "namespace": listing["namespace"],
        "total": listing["total"],
        "datasets": rows,
    }


async def run_tool(name: str, raw_args: str, creds: Credentials) -> str:
    """The tool's result as the JSON text fed back to the model; a failure is
    fed back too (``{"error": ...}``) so the model can say so."""
    try:
        args = json.loads(raw_args or "{}")
        if not isinstance(args, dict):
            raise ValueError("arguments must be a JSON object")
        if name != LIST_DATASETS:
            raise ValueError(f"unknown tool {name}")
        result: Any = await asyncio.to_thread(_list_datasets, creds, args)
    except Exception as exc:  # noqa: BLE001 — the model is told, the loop goes on
        logger.info("openui spike tool %s failed: %s", name, exc)
        result = {"error": str(exc)}
    text = json.dumps(result, ensure_ascii=False, default=str)
    if len(text) > MAX_TOOL_RESULT_CHARS:
        # Prototype trim: enough for the model to answer from, flagged as cut.
        text = text[:MAX_TOOL_RESULT_CHARS] + ' …"(truncated)"'
    return text


def _event(payload: Dict[str, Any]) -> str:
    return f"data: {json.dumps(payload, ensure_ascii=False)}\n\n"


def _usage_dict(usage: Any) -> Dict[str, Any]:
    if usage is None:
        return {}
    dump = getattr(usage, "model_dump", None)
    return dump() if callable(dump) else dict(usage)


async def stream_answer(
    prompt: str,
    creds: Credentials,
    user_id: str,
    model: Optional[str] = None,
    variant: str = "query",
) -> AsyncIterator[str]:
    """SSE lines for one answer: model rounds until it stops calling tools."""
    try:
        system = load_system_prompt(variant)
        ref = await asyncio.to_thread(resolve_model, model, user_id)
        provider_name, model_id = parse_ref(ref)
        provider = get_provider(provider_name)
        if not isinstance(provider, OpenAIProvider):
            raise ProviderError(f"{provider_name} cannot stream tool calls")
        if not provider.configured(creds):
            raise ProviderError(
                "No model endpoint configured: add your API key in Settings"
            )
    except Exception as exc:  # noqa: BLE001
        yield _event({"type": "error", "message": str(exc)})
        return

    messages: List[Dict[str, Any]] = [
        {"role": "system", "content": system},
        {"role": "user", "content": prompt},
    ]
    totals: Dict[str, int] = {}
    # Round 1's prompt tokens: the system prompt plus the user's prompt.
    first_prompt_tokens: Optional[int] = None
    try:
        async with provider.build_client(creds) as client:
            for round_no in range(1, MAX_ROUNDS + 1):
                stream = await client.chat.completions.create(
                    model=model_id,
                    messages=messages,
                    tools=openai_tools(),
                    max_tokens=MAX_TOKENS,
                    stream=True,
                    stream_options={"include_usage": True},
                )
                text_parts: List[str] = []
                calls: Dict[int, Dict[str, str]] = {}
                finish = None
                # The last usage the round reports (some backends repeat a
                # running total on several chunks): counted once per round.
                round_usage: Dict[str, Any] = {}
                async for chunk in stream:
                    if chunk.usage is not None:
                        round_usage = _usage_dict(chunk.usage)
                    if not chunk.choices:
                        continue
                    choice = chunk.choices[0]
                    delta = choice.delta
                    if delta is not None and delta.content:
                        text_parts.append(delta.content)
                        yield _event(
                            {"type": "text", "round": round_no, "delta": delta.content}
                        )
                    for tc in (delta.tool_calls if delta is not None else None) or []:
                        slot = calls.setdefault(
                            tc.index, {"id": "", "name": "", "arguments": ""}
                        )
                        if tc.id:
                            slot["id"] = tc.id
                        if tc.function is not None:
                            name = tc.function.name or ""
                            # Usually sent once; some backends repeat it whole.
                            if name and name != slot["name"]:
                                slot["name"] += name
                            slot["arguments"] += tc.function.arguments or ""
                    if choice.finish_reason:
                        finish = choice.finish_reason

                if round_usage:
                    for key in ("prompt_tokens", "completion_tokens", "total_tokens"):
                        if isinstance(round_usage.get(key), int):
                            totals[key] = totals.get(key, 0) + round_usage[key]
                    if first_prompt_tokens is None and isinstance(
                        round_usage.get("prompt_tokens"), int
                    ):
                        first_prompt_tokens = round_usage["prompt_tokens"]
                    yield _event({"type": "usage", "round": round_no, **round_usage})

                if not calls:
                    yield _event(
                        {
                            "type": "done",
                            "rounds": round_no,
                            "model": ref,
                            "finish_reason": finish,
                            "totals": totals,
                            "first_prompt_tokens": first_prompt_tokens,
                            "variant": variant,
                            "system_prompt_chars": len(system),
                        }
                    )
                    return

                ordered = [calls[i] for i in sorted(calls)]
                messages.append(
                    {
                        "role": "assistant",
                        "content": "".join(text_parts) or None,
                        "tool_calls": [
                            {
                                "id": c["id"] or f"call_{round_no}_{i}",
                                "type": "function",
                                "function": {
                                    "name": c["name"],
                                    "arguments": c["arguments"] or "{}",
                                },
                            }
                            for i, c in enumerate(ordered)
                        ],
                    }
                )
                for i, c in enumerate(ordered):
                    result = await run_tool(c["name"], c["arguments"], creds)
                    yield _event(
                        {
                            "type": "tool",
                            "name": c["name"],
                            "arguments": c["arguments"],
                            "result_chars": len(result),
                            "error": result.startswith('{"error"'),
                        }
                    )
                    messages.append(
                        {
                            "role": "tool",
                            "tool_call_id": c["id"] or f"call_{round_no}_{i}",
                            "content": result,
                        }
                    )
            yield _event(
                {"type": "error", "message": f"Stopped after {MAX_ROUNDS} rounds"}
            )
    except Exception as exc:  # noqa: BLE001 — reported in the stream
        logger.warning("openui spike stream failed: %s", exc)
        yield _event({"type": "error", "message": str(exc)})


if __name__ == "__main__":
    # The tool specs for Next's prompt script (apps/next/openui-spike/tools.json).
    json.dump(TOOLS, sys.stdout, indent=2)
    sys.stdout.write("\n")
