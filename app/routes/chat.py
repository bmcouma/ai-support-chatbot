from fastapi import APIRouter
from app.models.schemas import ChatRequest, ChatResponse, ResetRequest, ResetResponse
from app.services.support_service import handle_message
from app.memory.session_store import clear_session
from app.core.logger import logger

router = APIRouter()


@router.post("/chat", response_model=ChatResponse, summary="Send a support message")
async def chat(request: ChatRequest):
    """
    Main support chat endpoint.

    Accepts a session ID and user message.
    Returns an AI-generated reply, status, and escalation flag.
    """
    try:
        result = await handle_message(request.session_id, request.message)
        return ChatResponse(**result)

    except Exception as e:
        logger.error(f"Session [{request.session_id}] — Unhandled error: {str(e)}")
        # On any unhandled failure, escalate — route to human rather than fail silently
        return ChatResponse(
            reply=(
                "Something went wrong on our end. I'm escalating this to our support team. "
                "Please try again in a moment or email us directly."
            ),
            status="error",
            escalation=True,
        )


@router.post("/reset", response_model=ResetResponse, summary="Clear a session")
async def reset_session(request: ResetRequest):
    """
    Clear all session history and metadata for the given session ID.
    Useful for starting a fresh conversation or during testing.
    """
    cleared = clear_session(request.session_id)
    if cleared:
        logger.info(f"Session [{request.session_id}] — Cleared by user request")
        return ResetResponse(status="session cleared", session_id=request.session_id)
    else:
        logger.info(f"Session [{request.session_id}] — Reset called on non-existent session")
        return ResetResponse(status="session not found", session_id=request.session_id)
