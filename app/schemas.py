from pydantic import BaseModel
from typing import Optional
from uuid import UUID
from datetime import datetime


class AgentCreate(BaseModel):
    name: str
    type: str
    status: str


class AgentStatusUpdate(BaseModel):
    status: str


class AgentResponse(BaseModel):
    id: UUID
    name: str
    type: str
    created_at: datetime
    last_updated: Optional[datetime]
    current_status: Optional[str]
    summary: Optional[str]

    class Config:
        from_attributes = True