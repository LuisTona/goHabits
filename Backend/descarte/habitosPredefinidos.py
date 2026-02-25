from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
import psycopg2
from app.core.conexion import obtener_conexion

router = APIRouter(
    prefix="/habitosPredefinidos",
    tags=["habitosPredefinidos"]
)

@router.get("/")
def obtener_habitos_predefinidos():
    conexion = obtener_conexion()
    if conexion is None:
        raise HTTPException(status_code=500, detail="Error de conexión a la base de datos")

    cursor = conexion.cursor()
    try:
        cursor.execute("SELECT id, habito FROM habitos_predefinidos")
        resultados = cursor.fetchall()

        habitos = []
        for fila in resultados:
            habito = {
                "id": fila[0],
                "nombre": fila[1],
            }
            habitos.append(habito)

        return {"habitos_predefinidos": habitos}
    finally:
        cursor.close()
        conexion.close()