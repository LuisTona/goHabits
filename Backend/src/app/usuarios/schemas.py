from datetime import date
from typing import Optional

from pydantic import BaseModel, Field, field_validator
import re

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
    newContrasena: Optional[str] = None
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
    @field_validator("nombre")
    @classmethod
    def validar_username(cls, value):
        if len(value.strip()) < 3:
            raise ValueError("El usuario debe tener mínimo 3 caracteres")
        return value

    @field_validator("newContrasena")
    @classmethod
    def validar_password(cls, value):
        if len(value.strip()) < 8:
            raise ValueError("La contraseña debe tener mínimo 8 caracteres")
        return value
    @field_validator("correo")
    @classmethod
    def validar_email(cls, value):

        value = value.strip()

        if not value:
            raise ValueError("El correo electrónico es obligatorio")

        regex = r"^[\w\.-]+@[\w\.-]+\.\w+$"

        if not re.match(regex, value):
            raise ValueError("Introduce un correo electrónico válido ejemplo@ejemplo.ejemplo")

        return value
    
class AceptarSolicitudRequest(BaseModel):
    idNotificacion: int

class ComentarioRequest(BaseModel):
    comentario:str
    
class EditarHabitoRequest(BaseModel):
    frecuencia: str
    objetivo: int
    tiempo: int
    notificaciones: bool