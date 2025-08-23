from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
import uuid

class ChatMessage(BaseModel):
    id: str
    session_id: str
    user_id: str
    message: str
    response: str
    timestamp: datetime
    message_type: str = "user"  # "user" or "ai"
    metadata: Optional[dict] = None

class ChatSession(BaseModel):
    id: str
    user_id: str
    created_at: datetime
    updated_at: datetime
    title: Optional[str] = None
    message_count: int = 0
    is_active: bool = True

class ChatHistory(BaseModel):
    session_id: str
    user_id: str
    messages: List[ChatMessage]
    total_messages: int
    session_title: Optional[str] = None

class CreateSessionRequest(BaseModel):
    user_id: str
    title: Optional[str] = None

class ChatRequest(BaseModel):
    session_id: str
    user_id: str
    message: str
    include_history: bool = True
    history_limit: int = 10

class ChatResponse(BaseModel):
    session_id: str
    user_id: str
    message: str
    response: str
    timestamp: datetime
    context_used: List[str] = []
    history_summary: Optional[str] = None
    metadata: Optional[dict] = None  # Thêm metadata để lưu thông tin xử lý

class SessionListResponse(BaseModel):
    sessions: List[ChatSession]
    total_sessions: int

class SessionSummaryRequest(BaseModel):
    session_id: str
    user_id: str
