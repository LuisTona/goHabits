from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
import psycopg2
from app.core.conexion import obtener_conexion
from app.auth.security import get_current_user

router = APIRouter(
    prefix="/habitosUsuarios",
    tags=["habitosUsuarios"]
)

class HabitoUsuario(BaseModel):
    userId: int
    nombre: str
    frecuencia: str
    goal: int = Field(ge=0)
    tiempo: int = Field(ge=0)  # duración en minutos
    notificaciones: bool
    personalizado: bool

@router.post("/crearHabito")
async def agregar_habito_usuario(habito: HabitoUsuario, userId: int = Depends(get_current_user)):
    try:
        conexion = obtener_conexion()
        cursor = conexion.cursor()
        consulta = "INSERT INTO usuarios_habitos (id_usuario, habito, personalizado, notificaciones, frecuencia, objetivo, tiempo) VALUES (%s, %s, %s, %s, %s, %s, %s)"
        cursor.execute(consulta, (userId, habito.nombre, habito.personalizado, habito.notificaciones, habito.frecuencia, habito.goal, habito.tiempo))
        conexion.commit()
        cursor.close()
        conexion.close()
        return {"mensaje": "Hábito agregado exitosamente"}
    except Exception as e:
        print(f"Error al agregar hábito: {e}")
        raise HTTPException(status_code=500, detail=str(e))