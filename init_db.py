from datetime import datetime
from typing import Optional
from sqlmodel import SQLModel, Field, create_engine


class Event(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    title: str
    description: Optional[str] = None
    address_text: str
    lat: Optional[float] = None
    lng: Optional[float] = None
    start_at: Optional[datetime] = None
    status: str = Field(default="todo")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)


class GeocodeCache(SQLModel, table=True):
    address_hash: str = Field(primary_key=True)
    address_text: str
    lat: float
    lng: float
    provider: str = Field(default="nominatim")
    resolved_at: datetime = Field(default_factory=datetime.utcnow)


def main():
    # Criar engine para SQLite
    engine = create_engine("sqlite:///data.db")
    
    # Criar todas as tabelas
    SQLModel.metadata.create_all(engine)
    
    print("Banco de dados criado com sucesso!")


if __name__ == "__main__":
    main()
