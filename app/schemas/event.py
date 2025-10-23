from datetime import datetime
from typing import Optional
from pydantic import BaseModel

class EventCreate(BaseModel):
    title: str
    description: Optional[str] = None
    address_text: str
    lat: Optional[float] = None
    lng: Optional[float] = None
    start_at: Optional[datetime] = None
    status: str = "todo"

class EventUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    address_text: Optional[str] = None
    lat: Optional[float] = None
    lng: Optional[float] = None
    start_at: Optional[datetime] = None
    status: Optional[str] = None

class EventRead(BaseModel):
    id: int
    title: str
    description: Optional[str] = None
    address_text: str
    lat: Optional[float] = None
    lng: Optional[float] = None
    start_at: Optional[datetime] = None
    status: str
    created_at: datetime
    updated_at: datetime
