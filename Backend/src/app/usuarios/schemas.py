from datetime import date
from typing import Optional

from pydantic import BaseModel, Field

class HabitoUsuario(BaseModel):
    nombre: str
    frecuencia: str
    goal: int = Field(ge=0)
    tiempo: int = Field(ge=0)  # duración en segundos
    notificaciones: bool
    personalizado: bool
    
class Publicacion(BaseModel):
    url: str
    descripcion: str
    ox: int
    oy: int

class HabitoUsuarioResponse(BaseModel):
    id: int
    nombre: str
    diasCompletados: int
    completadoHoy: Optional[bool]
    fechaCreacion: str
    estado: str
    horaInicio: Optional[str]
    duracionHabito: int
    duracionRestante: Optional[int]
    completado: Optional[bool]
    urlImagen: str
    siguienteNivel: int

class PerfilUsuario(BaseModel):
    nombre: str
    apellido: Optional[str] = None
    nacimiento: Optional[date] = None
    correo: str
    oldContraseña: Optional[str] = None
    newContraseña: Optional[str] = None
    telefono: Optional[str] = None
    direccion: Optional[str] = None
    
    