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

class Chunks(BaseModel):
    id: str
    doc_id: str
    text: str
    embeddings: List[float]
    position: int

# query request and response
class QueryRequest(BaseModel):
    question: str = Field(..., min_length=1)
    top_k: int = 5

class Source(BaseModel):
    doc_name: str
    snippet: Optional[str] = None
    score: Optional[float] = None


# error response
class ErrorResponse(BaseModel):
    error: str
    message: str
    detail: Optional[str] = None