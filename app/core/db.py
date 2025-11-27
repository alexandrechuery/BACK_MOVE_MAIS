from sqlmodel import SQLModel, create_engine, Session, text
from app.core.config import settings
from app.models.event import Event
from app.models.user import User

# Criar engine
if settings.DATABASE_URL.startswith("sqlite"):
    engine = create_engine(settings.DATABASE_URL, connect_args={"check_same_thread": False})
else:
    engine = create_engine(settings.DATABASE_URL)

def init_db():
    """Inicializa o banco de dados"""
    # Criar todas as tabelas
    SQLModel.metadata.create_all(engine)
    
    if settings.DATABASE_URL.startswith("sqlite"):
        # Habilitar WAL para SQLite
        with engine.connect() as conn:
            conn.execute(text("PRAGMA journal_mode=WAL;"))

def get_session():
    """Dependency para obter sessão do banco"""
    with Session(engine) as session:
        yield session
