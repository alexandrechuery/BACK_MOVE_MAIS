from datetime import datetime
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, Request
from sqlmodel import Session, select, and_, or_
from app.core.db import get_session
from app.models.event import Event
from app.models.user import User
from app.routers.auth import get_current_user
from app.schemas.event import EventCreate, EventUpdate, EventRead

router = APIRouter(prefix="/events", tags=["events"])

@router.post("/", response_model=EventRead)
def create_event(
    event: EventCreate,
    request: Request,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    """Criar novo evento"""
    event_data = event.dict()
    event_data["user_id"] = current_user.id
    db_event = Event(**event_data)
    session.add(db_event)
    session.commit()
    session.refresh(db_event)
    return db_event

@router.get("/", response_model=List[EventRead])
def list_events(
    request: Request,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user),
    status: Optional[str] = Query(None, description="Filtrar por status"),
    date_from: Optional[datetime] = Query(None, description="Data inicial"),
    date_to: Optional[datetime] = Query(None, description="Data final"),
    q: Optional[str] = Query(None, description="Buscar em title e description")
):
    """Listar eventos com filtros opcionais (apenas do usuário atual)"""
    query = select(Event).where(Event.user_id == current_user.id)
    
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
def get_event(
    event_id: int,
    request: Request,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    """Obter evento por ID"""
    event = session.get(Event, event_id)
    if not event:
        raise HTTPException(status_code=404, detail="Evento não encontrado")
    
    # Verificar se o evento pertence ao usuário
    if event.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Acesso negado")
    
    return event

@router.put("/{event_id}", response_model=EventRead)
def update_event(
    event_id: int,
    event_update: EventUpdate,
    request: Request,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    """Atualizar evento"""
    event = session.get(Event, event_id)
    if not event:
        raise HTTPException(status_code=404, detail="Evento não encontrado")
    
    # Verificar se o evento pertence ao usuário
    if event.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Acesso negado")
    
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
def delete_event(
    event_id: int,
    request: Request,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    """Excluir evento"""
    event = session.get(Event, event_id)
    if not event:
        raise HTTPException(status_code=404, detail="Evento não encontrado")
    
    # Verificar se o evento pertence ao usuário
    if event.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Acesso negado")
    
    session.delete(event)
    session.commit()
    return {"message": "Evento excluído com sucesso"}
