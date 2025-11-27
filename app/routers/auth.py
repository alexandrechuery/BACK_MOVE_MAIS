from fastapi import APIRouter, Depends, HTTPException, status, Request
from fastapi.security import OAuth2PasswordRequestForm
from sqlmodel import Session, select
from typing import Optional
import logging
from app.core.db import get_session
from app.core.security import verify_password, get_password_hash, create_access_token, decode_access_token
from app.models.user import User
from app.schemas.auth import UserRegister, UserLogin, Token, UserRead

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/auth", tags=["auth"])

def get_token_from_request(request: Request) -> Optional[str]:
    """Extrai o token do header Authorization"""
    authorization = request.headers.get("Authorization")
    if authorization:
        try:
            scheme, token = authorization.split()
            if scheme.lower() == "bearer":
                return token
        except ValueError:
            pass
    return None

def get_current_user(
    request: Request,
    session: Session = Depends(get_session)
) -> User:
    """Obtém o usuário atual a partir do token"""
    # Extrair token diretamente do header Authorization
    token = get_token_from_request(request)
    
    # Log do header Authorization recebido
    auth_header = request.headers.get("Authorization")
    if auth_header:
        logger.info(f"Header Authorization recebido: {auth_header[:50]}...")
    else:
        logger.warning("Header Authorization não encontrado")
        logger.warning(f"Headers disponíveis: {list(request.headers.keys())}")
    
    if token:
        logger.info(f"Token extraído: {token[:20]}...")
    else:
        logger.warning("Token não pôde ser extraído do header Authorization")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token não fornecido. Faça login para continuar.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    logger.info(f"Chamando decode_access_token com token: {token[:50]}...")
    payload = decode_access_token(token)
    logger.info(f"Resultado de decode_access_token: {payload}")
    if payload is None:
        logger.error("Token inválido ou expirado - decode_access_token retornou None")
        logger.error(f"Token completo: {token}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token inválido ou expirado",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    logger.info(f"Payload decodificado: {payload}")
    
    user_id_str = payload.get("sub")
    if user_id_str is None:
        logger.error(f"Token sem user_id (sub). Payload: {payload}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token inválido",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Converter string para int porque 'sub' é armazenado como string no token
    try:
        user_id = int(user_id_str)
    except (ValueError, TypeError):
        logger.error(f"user_id inválido no token: {user_id_str}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token inválido",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    logger.info(f"Buscando usuário com ID: {user_id}")
    user = session.get(User, user_id)
    if user is None:
        logger.error(f"Usuário {user_id} não encontrado no banco")
        # Listar todos os usuários para debug
        all_users = session.exec(select(User)).all()
        logger.error(f"Usuários existentes no banco: {[u.id for u in all_users]}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuário não encontrado",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    if not user.is_active:
        logger.warning(f"Usuário {user_id} está inativo")
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Usuário inativo"
        )
    
    logger.debug(f"Usuário autenticado: {user.username} (ID: {user.id})")
    return user

@router.post("/register", response_model=UserRead, status_code=status.HTTP_201_CREATED)
def register(user_data: UserRegister, session: Session = Depends(get_session)):
    """Registra um novo usuário"""
    try:
        # Validações básicas
        if not user_data.email or not user_data.email.strip():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email é obrigatório"
            )
        
        if not user_data.username or not user_data.username.strip():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Username é obrigatório"
            )
        
        if not user_data.password or len(user_data.password) < 6:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="A senha deve ter pelo menos 6 caracteres"
            )
        
        # Verificar se email já existe
        existing_user = session.exec(select(User).where(User.email == user_data.email.lower().strip())).first()
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email já cadastrado. Use outro email ou faça login."
            )
        
        # Verificar se username já existe
        existing_username = session.exec(select(User).where(User.username == user_data.username.strip())).first()
        if existing_username:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Username já cadastrado. Escolha outro username."
            )
        
        # Criar novo usuário
        hashed_password = get_password_hash(user_data.password)
        new_user = User(
            email=user_data.email.lower().strip(),
            username=user_data.username.strip(),
            hashed_password=hashed_password
        )
        session.add(new_user)
        session.flush()  # Flush para obter o ID sem fazer commit completo
        session.refresh(new_user)
        session.commit()
        
        logger.info(f"Novo usuário registrado: {new_user.username} ({new_user.email})")
        
        # Retornar usando UserRead para garantir serialização correta
        return UserRead(
            id=new_user.id,
            email=new_user.email,
            username=new_user.username,
            is_active=new_user.is_active
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Erro ao registrar usuário: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erro interno do servidor ao criar conta. Por favor, tente novamente mais tarde."
        )

@router.post("/login", response_model=Token)
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    session: Session = Depends(get_session)
):
    """Autentica usuário e retorna token"""
    # Buscar usuário por username
    user = session.exec(select(User).where(User.username == form_data.username)).first()
    
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Username ou senha incorretos",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Usuário inativo"
        )
    
    # Criar token
    # Converter user.id para string porque python-jose exige que 'sub' seja string
    access_token = create_access_token(data={"sub": str(user.id)})
    return {"access_token": access_token, "token_type": "bearer"}

@router.get("/me", response_model=UserRead)
def get_current_user_info(current_user: User = Depends(get_current_user)):
    """Retorna informações do usuário atual"""
    return current_user

