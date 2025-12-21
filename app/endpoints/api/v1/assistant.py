"""AI Assistant chat endpoints."""

from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse

from app.dependencies import get_agent_service
from app.services.agent import AgentService
from app.services.agent.agent_models import AgentResponse

from .schemas import (
    AssistantRequest,
    AssistantResponse,
    ResponseMetadataResponse,
    ToolCallMetadataResponse,
)

router = APIRouter(prefix="/assistant", tags=["assistant"])


@router.post("", response_model=AssistantResponse)
async def chat_with_assistant(
    request: AssistantRequest,
    agent_service: AgentService = Depends(get_agent_service),
):
    """
    Chat with the AI assistant using observation gate architecture.

    The agent uses a workflow with observation gate that allows it to:
    - React to actual tool results
    - Self-correct when categories aren't found
    - Request clarification when needed

    Set include_metadata=True to see processing details (intent, tools called, etc.)
    """
    result = await agent_service.chat(
        user_message=request.message,
        user_id=request.user_id,
        include_metadata=request.include_metadata,
    )

    # Handle both string and AgentResponse returns
    if isinstance(result, AgentResponse):
        metadata_response = None
        if result.metadata:
            metadata_response = ResponseMetadataResponse(
                intent=result.metadata.intent,
                confidence=result.metadata.confidence,
                tools_called=[
                    ToolCallMetadataResponse(
                        name=tc.name,
                        status=tc.status,
                        duration_ms=tc.duration_ms,
                    )
                    for tc in result.metadata.tools_called
                ],
                observation_decision=result.metadata.observation_decision,
                latency_ms=result.metadata.latency_ms,
                follow_up_used=result.metadata.follow_up_used,
            )
        return AssistantResponse(response=result.response, metadata=metadata_response)

    return AssistantResponse(response=result)


@router.post("/stream")
async def chat_with_assistant_stream(
    request: AssistantRequest,
    agent_service: AgentService = Depends(get_agent_service),
):
    """
    Chat with the AI assistant with streaming response.

    Returns a text/event-stream response that streams the assistant's reply
    as it is generated. This provides better UX for long responses.
    """

    async def generate():
        async for chunk in agent_service.chat_stream(
            user_message=request.message,
            user_id=request.user_id,
        ):
            yield chunk

    return StreamingResponse(
        generate(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
        },
    )
