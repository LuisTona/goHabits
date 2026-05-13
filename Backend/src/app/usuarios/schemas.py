from datetime import date
from typing import Optional

from pydantic import BaseModel, Field, field_validator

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
    idHabito:int
    tipo:str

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
    privacidad: Optional[bool] = False
    @field_validator("nacimiento")
    @classmethod
    def validar_edad(cls, value: date):

        hoy = date.today()

        edad = hoy.year - value.year - (
            (hoy.month, hoy.day) < (value.month, value.day)
        )

        if edad < 16:
            raise ValueError("Debes tener al menos 16 años")

        return value
    
class AceptarSolicitudRequest(BaseModel):
    idNotificacion: int

class ComentarioRequest(BaseModel):
    comentario:str