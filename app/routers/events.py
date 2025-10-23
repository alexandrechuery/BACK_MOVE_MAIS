from datetime import datetime
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlmodel import Session, select, and_, or_
from app.core.db import get_session
from app.models.event import Event
from app.schemas.event import EventCreate, EventUpdate, EventRead

router = APIRouter(prefix="/events", tags=["events"])

@router.post("/", response_model=EventRead)
def create_event(event: EventCreate, session: Session = Depends(get_session)):
    """Criar novo evento"""
    db_event = Event(**event.dict())
    session.add(db_event)
    session.commit()
    session.refresh(db_event)
    return db_event

@router.get("/", response_model=List[EventRead])
def list_events(
    session: Session = Depends(get_session),
    status: Optional[str] = Query(None, description="Filtrar por status"),
    date_from: Optional[datetime] = Query(None, description="Data inicial"),
    date_to: Optional[datetime] = Query(None, description="Data final"),
    q: Optional[str] = Query(None, description="Buscar em title e description")
):
    """Listar eventos com filtros opcionais"""
    query = select(Event)
    
    # Filtros
    if status:
        query = query.where(Event.status == status)
    
    if date_from:
        query = query.where(Event.start_at >= date_from)
    
    if date_to:
        query = query.where(Event.start_at <= date_to)
    
    if q:
        search_filter = or_(
            Event.title.contains(q),
            Event.description.contains(q)
        )
        query = query.where(search_filter)
    
    # Ordenação: start_at nulos por último, depois por start_at asc
    query = query.order_by(
        Event.start_at.is_(None),
        Event.start_at.asc()
    )
    
    events = session.exec(query).all()
    return events

@router.get("/{event_id}", response_model=EventRead)
def get_event(event_id: int, session: Session = Depends(get_session)):
    """Obter evento por ID"""
    event = session.get(Event, event_id)
    if not event:
        raise HTTPException(status_code=404, detail="Evento não encontrado")
    return event

@router.put("/{event_id}", response_model=EventRead)
def update_event(
    event_id: int, 
    event_update: EventUpdate, 
    session: Session = Depends(get_session)
):
    """Atualizar evento"""
    event = session.get(Event, event_id)
    if not event:
        raise HTTPException(status_code=404, detail="Evento não encontrado")
    
    # Atualizar apenas campos fornecidos
    update_data = event_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(event, field, value)
    
    # Atualizar timestamp
    event.updated_at = datetime.utcnow()
    
    session.add(event)
    session.commit()
    session.refresh(event)
    return event

@router.delete("/{event_id}")
def delete_event(event_id: int, session: Session = Depends(get_session)):
    """Excluir evento"""
    event = session.get(Event, event_id)
    if not event:
        raise HTTPException(status_code=404, detail="Evento não encontrado")
    
    session.delete(event)
    session.commit()
    return {"message": "Evento excluído com sucesso"}
