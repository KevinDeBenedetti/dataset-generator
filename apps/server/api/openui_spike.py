"""PROTOTYPE (#426, branch spike/openui, never merged): stream one OpenUI
answer. See services/openui_spike.py."""

from typing import Literal, Optional

from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

from server.api.deps import get_credentials
from server.models.user import User
from server.services import openui_spike
from server.services.auth import get_current_user
from server.services.credentials import Credentials

router = APIRouter(prefix="/openui-spike", tags=["openui-spike"])


class OpenUISpikeRequest(BaseModel):
    prompt: str = Field(..., min_length=1, max_length=4000)
    model: Optional[str] = Field(
        None, description="Model reference (default: your LLM)"
    )
    variant: Literal["query", "server"] = Field(
        "query",
        description="query: tool as a ToolSpec in the prompt; server: function calling only",
    )


@router.post("/stream", summary="Stream one OpenUI answer (prototype)")
async def stream(
    body: OpenUISpikeRequest,
    user: User = Depends(get_current_user),
    creds: Credentials = Depends(get_credentials),
) -> StreamingResponse:
    return StreamingResponse(
        openui_spike.stream_answer(
            body.prompt, creds, user.id, body.model, body.variant
        ),
        media_type="text/event-stream",
        # No proxy buffering (nginx honours it; Next's /api rewrite streams).
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )
