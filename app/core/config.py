import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./data.db")
    APP_NAME: str = "Todo Events API"
    # CORS - permite origens do frontend
    FRONTEND_URL: str = os.getenv("FRONTEND_URL", "http://localhost:5173")
    # Para produção, pode usar "*" ou listar domínios específicos
    CORS_ORIGINS: list = os.getenv("CORS_ORIGINS", "http://localhost:5173,http://localhost:3000,http://127.0.0.1:5173,http://127.0.0.1:3000,https://front-move-mais.vercel.app").split(",")

settings = Settings()
