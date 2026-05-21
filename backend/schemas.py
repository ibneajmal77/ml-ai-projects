from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class AgentCreate(BaseModel):
    name: str
    email: str
    color: str = "#6366f1"


class AgentResponse(BaseModel):
    id: int
    name: str
    email: str
    color: str
    created_at: datetime

    model_config = {"from_attributes": True}


class MessageCreate(BaseModel):
    author: str
    body: str


class MessageResponse(BaseModel):
    id: int
    ticket_id: int
    author: str
    body: str
    created_at: datetime

    model_config = {"from_attributes": True}


class TicketCreate(BaseModel):
    subject: str
    body: str
    customer_name: str
    customer_email: str
    priority: str = "medium"


class TicketPatch(BaseModel):
    status: Optional[str] = None
    priority: Optional[str] = None
    assigned_to: Optional[int] = None


class TicketResponse(BaseModel):
    id: int
    subject: str
    body: str
    customer_name: str
    customer_email: str
    status: str
    priority: str
    sentiment: Optional[str] = None
    sentiment_reason: Optional[str] = None
    assigned_to: Optional[int] = None
    agent: Optional[AgentResponse] = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class TicketWithMessages(TicketResponse):
    messages: list[MessageResponse] = []

    model_config = {"from_attributes": True}


class SentimentRequest(BaseModel):
    ticket_id: int
    body: str


class SentimentResponse(BaseModel):
    sentiment: str
    confidence: float
    reason: str


class DraftRequest(BaseModel):
    ticket_id: int


class DraftResponse(BaseModel):
    draft: str
