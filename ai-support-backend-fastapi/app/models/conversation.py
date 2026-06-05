from typing import Optional
from pydantic import BaseModel, Field
from datetime import datetime


class MessageInput(BaseModel):
    name: Optional[str] = Field(
        default=None,
        min_length=1,
        description="Nome do cliente"
    )
    phone: str = Field(..., min_length=1, description="Telefone do cliente")
    message: str = Field(..., min_length=1, description="Mensagem do cliente")
    timestamp: Optional[str] = Field(default=None, description="Data/hora da mensagem")


class ConversationResponse(BaseModel):
    conversation_id: str
    name: Optional[str] = None
    phone: str
    message: str
    timestamp: Optional[str] = None
    intent: str
    status: str
    suggested_response: str
    created_at: datetime