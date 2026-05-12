
from pydantic import BaseModel, field_validator
import re

class UsuarioLogin(BaseModel):
    username: str
    password: str
    
class UsuarioRegistro(BaseModel):
    username: str
    password: str
    email: str
    
    @field_validator("username")
    @classmethod
    def validar_username(cls, value):
        if len(value.strip()) < 3:
            raise ValueError("El usuario debe tener mínimo 3 caracteres")
        return value

    @field_validator("password")
    @classmethod
    def validar_password(cls, value):
        if len(value.strip()) < 8:
            raise ValueError("La contraseña debe tener mínimo 8 caracteres")
        return value
    @field_validator("email")
    @classmethod
    def validar_email(cls, value):

        value = value.strip()

        if not value:
            raise ValueError("El correo electrónico es obligatorio")

        regex = r"^[\w\.-]+@[\w\.-]+\.\w+$"

        if not re.match(regex, value):
            raise ValueError("Introduce un correo electrónico válido ejemplo@ejemplo.ejemplo")

        return value
    
class MessageResponse(BaseModel):
    message: str
    
class TokenResponse(BaseModel):
    access_token: str
    token_type: str