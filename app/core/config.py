import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./data.db")
    APP_NAME: str = "Todo Events API"

settings = Settings()
