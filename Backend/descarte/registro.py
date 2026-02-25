from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
import psycopg2 
import bcrypt
from src.conexion import obtener_conexion

router = APIRouter(
    prefix="/registro",
    tags=["registro"]
)

class Usuario(BaseModel):
    username: str
    password: str
    email: str
    

@router.post("/")
def registro(usuario: Usuario):
    conn = obtener_conexion()
    if not conn:
        raise HTTPException(status_code=500, detail="No se pudo conectar con la base de datos")
    
    cursor = conn.cursor()
    hashed = bcrypt.hashpw(usuario.password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

    try:
        cursor.execute(
            "INSERT INTO usuarios (username, password, mail) VALUES (%s, %s, %s);",
            (usuario.username, hashed, usuario.email)
        )
        conn.commit()
    except psycopg2.Error as e:
        conn.rollback()
        raise HTTPException(status_code=400, detail=f"No se pudo registrar el usuario: {e}")
    finally:
        cursor.close()
        conn.close()
    return {"message":f"Usuario {usuario.username} creado con exito"}