from pydantic import BaseModel, Field
from typing import Optional


class ClientCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    phone: str = Field(..., min_length=8, max_length=20, description="Format international: +33612345678")
    tags: Optional[str] = Field(default="", description="Tags séparés par des virgules: vip, premium")


class ClientUpdate(BaseModel):
    name: Optional[str] = None
    phone: Optional[str] = None
    tags: Optional[str] = None
    active: Optional[bool] = None


class ClientOut(BaseModel):
    id: int
    name: str
    phone: str
    tags: str
    active: bool
    created_at: str


class MessageSend(BaseModel):
    content: str = Field(..., min_length=1, max_length=1600, description="Texte du message SMS")
    recipient_ids: Optional[list[int]] = Field(default=None, description="IDs des clients cibles. Vide = tous les clients actifs")
    tags: Optional[str] = Field(default=None, description="Envoyer uniquement aux clients avec ces tags")


class MessageOut(BaseModel):
    id: int
    content: str
    recipient_count: int
    status: str
    sent_at: Optional[str]
    created_at: str


class MessageBulkSend(BaseModel):
    content: str = Field(..., min_length=1, max_length=1600)
    phones: list[str] = Field(..., min_length=1, description="Liste de numéros de téléphone")


class SMSSend(BaseModel):
    to: str = Field(..., min_length=8, max_length=20, description="Numéro de téléphone du destinataire")
    text: str = Field(..., min_length=1, max_length=1600, description="Texte du message SMS")


class SMSSendResponse(BaseModel):
    success: bool
    message_id: Optional[int] = None
    provider_id: Optional[str] = None
    status: str = "sent"
    error: Optional[str] = None
