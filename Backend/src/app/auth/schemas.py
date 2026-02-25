
from pydantic import BaseModel


class UsuarioLogin(BaseModel):
    username: str
    password: str
    
class UsuarioRegistro(BaseModel):
    username: str
    password: str
    email: str

class MessageResponse(BaseModel):
    message: str
    
class TokenResponse(BaseModel):
    access_token: str
    token_type: str