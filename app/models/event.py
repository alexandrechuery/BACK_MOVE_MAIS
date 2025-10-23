from datetime import datetime
from typing import Optional
from sqlmodel import SQLModel, Field, Index

class Event(SQLModel, table=True):
    __tablename__ = "event"
    
    id: Optional[int] = Field(default=None, primary_key=True)
    title: str = Field(index=True)
    description: Optional[str] = None
    address_text: str
    lat: Optional[float] = Field(default=None, index=True)
    lng: Optional[float] = Field(default=None, index=True)
    start_at: Optional[datetime] = Field(default=None, index=True)
    status: str = Field(default="todo", index=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
