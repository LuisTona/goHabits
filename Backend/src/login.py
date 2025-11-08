from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
import bcrypt
import psycopg2
from src.conexion import obtener_conexion

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:4200",  #app Angular en desarrollo
        "http://127.0.0.1:4200",  #por si usa esa dirección
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)    

class UsuarioLogin(BaseModel):
    username: str
    password: str
    
# --------------------- LOGIN --------------------- #

@app.post("/login")
def login(usuario: UsuarioLogin):
    conexion = obtener_conexion()
    if conexion is None:
        raise HTTPException(status_code=500, detail="Error de conexión a la base de datos")

    cursor = conexion.cursor()
    try:
        cursor.execute("SELECT password FROM usuarios WHERE username = %s", (usuario.username,))
        resultado = cursor.fetchone()

        if resultado is None:
            raise HTTPException(status_code=401, detail="Usuario o contraseña incorrectos")

        hashed_password = resultado[0]

        if bcrypt.checkpw(usuario.password.encode('utf-8'), hashed_password.encode('utf-8')):
            return {"message": "Inicio de sesión exitoso"}
        else:
            raise HTTPException(status_code=401, detail="Usuario o contraseña incorrectos")
    finally:
        cursor.close()
        conexion.close()