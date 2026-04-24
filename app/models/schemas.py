from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    session_id: str = Field(..., min_length=1, description="Unique session identifier for conversation continuity")
    message: str = Field(..., min_length=1, max_length=1000, description="User's support message")


class ChatResponse(BaseModel):
    reply: str = Field(..., description="AI-generated support response")
    status: str = Field(..., description="Response status: success or error")
    escalation: bool = Field(..., description="True if the conversation should be handed to a human agent")


class ResetRequest(BaseModel):
    session_id: str = Field(..., min_length=1, description="Session ID to clear")


class ResetResponse(BaseModel):
    status: str
    session_id: str
