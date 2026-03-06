from pydantic import BaseModel, Field

class HabitoUsuario(BaseModel):
    nombre: str
    frecuencia: str
    goal: int = Field(ge=0)
    tiempo: int = Field(ge=0)  # duración en minutos
    notificaciones: bool
    personalizado: bool
    
class Publicacion(BaseModel):
    url: str
    descripcion: str
    ox: int
    oy: int