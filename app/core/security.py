import os
from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
import bcrypt

# Configuração para hash de senhas
# Usando bcrypt diretamente para evitar problemas de compatibilidade

# Configuração JWT
SECRET_KEY = os.getenv("SECRET_KEY", "your-secret-key-change-in-production")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30 * 24 * 60  # 30 dias

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verifica se a senha está correta"""
    return bcrypt.checkpw(plain_password.encode('utf-8'), hashed_password.encode('utf-8'))

def get_password_hash(password: str) -> str:
    """Gera hash da senha"""
    # Limitar senha a 72 bytes (limite do bcrypt)
    password_bytes = password[:72].encode('utf-8')
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password_bytes, salt)
    return hashed.decode('utf-8')

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    """Cria token JWT"""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    # Converter datetime para timestamp Unix (int)
    to_encode.update({"exp": int(expire.timestamp())})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def decode_access_token(token: str) -> Optional[dict]:
    """Decodifica token JWT"""
    import logging
    # Usar o mesmo logger que está funcionando em auth.py
    logger = logging.getLogger("app.routers.auth")
    
    try:
        logger.info(f"[SECURITY] Tentando decodificar token...")
        logger.info(f"[SECURITY] SECRET_KEY (primeiros 20): {SECRET_KEY[:20]}...")
        logger.info(f"[SECURITY] ALGORITHM: {ALGORITHM}")
        
        # Decodificar com verificação completa
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        logger.info(f"[SECURITY] Token decodificado com sucesso! Payload: {payload}")
        return payload
    except JWTError as e:
        logger.error(f"[SECURITY] Erro JWT ao decodificar token: {type(e).__name__}: {str(e)}")
        return None
    except Exception as e:
        logger.error(f"[SECURITY] Erro inesperado ao decodificar token: {type(e).__name__}: {str(e)}")
        return None

