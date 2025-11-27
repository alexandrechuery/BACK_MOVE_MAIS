from pydantic import BaseModel, EmailStr, Field, field_validator

class UserRegister(BaseModel):
    email: EmailStr = Field(..., description="Email do usuário")
    username: str = Field(..., min_length=3, max_length=50, description="Username do usuário")
    password: str = Field(..., min_length=6, max_length=100, description="Senha do usuário")
    
    @field_validator('username')
    @classmethod
    def validate_username(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError('Username não pode estar vazio')
        if len(v.strip()) < 3:
            raise ValueError('Username deve ter pelo menos 3 caracteres')
        if len(v.strip()) > 50:
            raise ValueError('Username deve ter no máximo 50 caracteres')
        return v.strip()
    
    @field_validator('password')
    @classmethod
    def validate_password(cls, v: str) -> str:
        if not v or len(v) < 6:
            raise ValueError('A senha deve ter pelo menos 6 caracteres')
        if len(v) > 100:
            raise ValueError('A senha deve ter no máximo 100 caracteres')
        return v

class UserLogin(BaseModel):
    username: str = Field(..., description="Username do usuário")
    password: str = Field(..., description="Senha do usuário")

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"

class UserRead(BaseModel):
    id: int
    email: str
    username: str
    is_active: bool
    
    class Config:
        from_attributes = True

