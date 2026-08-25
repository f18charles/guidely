from pydantic import BaseModel, Field
from typing import Optional, List
from enum import Enum
from datetime import datetime

class DocStatus(str, Enum):
    pending = "pending"
    indexed = "indexed"
    error = "error"

class Document(BaseModel):
    id: str
    doc_name: str
    status: DocStatus
    chunks: int
    updated_at: datetime

class DocumentContent(BaseModel):
    content: str
    editable: bool

class DocumentUpdate(BaseModel):
    content: str = Field(..., min_length=1)

class ReindexResult(BaseModel):
    reindexed: int
    failed: List[str]

class Chunks(BaseModel):
    id: str
    doc_id: str
    text: str
    embeddings: List[float]
    position: int

# query request and response
class QueryRequest(BaseModel):
    conversation_id: str | None = None
    question: str = Field(..., min_length=1)
    top_k: int = 5

class Source(BaseModel):
    doc_name: str
    snippet: Optional[str] = None
    score: Optional[float] = None

class QueryResponse(BaseModel):
    query_id: str
    conversation_id: str
    answer: str
    sources: List[Source]
    latency_ms: int

# conversations
class ChatMessage(BaseModel):
    id: int
    type: str  # "question" | "answer"
    content: str
    sources: List[Source] = []
    latency_ms: Optional[int] = None
    created_at: datetime
 
class ConversationSummary(BaseModel):
    id: str
    title: str
    user_id: int
    updated_at: datetime
    message_count: int
 
class ConversationDetail(BaseModel):
    id: str
    title: str
    created_at: datetime
    messages: List[ChatMessage]

# auth
class RegisterRequest(BaseModel):
    username: str = Field(..., min_length=3, max_length=64)
    password: str = Field(..., min_length=8, max_length=128)

class LoginRequest(BaseModel):
    username: str = Field(..., min_length=1)
    password: str = Field(..., min_length=1)

class UserOut(BaseModel):
    id: int
    username: str
    role: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut

# error response
class ErrorResponse(BaseModel):
    error: str
    message: str
    detail: Optional[str] = None