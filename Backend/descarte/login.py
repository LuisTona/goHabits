from datetime import timedelta,datetime
import secrets, hashlib
from fastapi import APIRouter, HTTPException, Response
from pydantic import BaseModel
import bcrypt
from app.auth.security import create_access_token
from app.core.conexion import obtener_conexion

router = APIRouter(
    prefix="/login",
    tags=["login"]    
)

class UsuarioLogin(BaseModel):
    username: str
    password: str
    
# --------------------- LOGIN --------------------- #

@router.post("/")
def login(usuario: UsuarioLogin, response: Response):
    conexion = obtener_conexion()
    if conexion is None:
        raise HTTPException(status_code=500, detail="Error de conexión a la base de datos")

    cursor = conexion.cursor()
    
    try:
        cursor.execute("SELECT id, password FROM usuarios WHERE username = %s", (usuario.username,))
        resultado = cursor.fetchall()

        if resultado is None:
            raise HTTPException(status_code=401, detail="Usuario o contraseña incorrectos")

        hashed_password = resultado[0][1]
        userId = resultado[0][0]

        if not bcrypt.checkpw(usuario.password.encode('utf-8'), hashed_password.encode('utf-8')):
            raise HTTPException(status_code=401, detail="Usuario o contraseña incorrectos")
        
        access_token = create_access_token(str(userId))
        
        
        refreshed_token = secrets.token_urlsafe(64)
         
        
        hashed_token = hashlib.sha256(refreshed_token.encode('utf-8')).hexdigest()
        fecha_expiracion = datetime.now() + timedelta(days=30)

        cursor.execute(
            "INSERT INTO sesiones (id_usuario, token, fecha_expiracion) VALUES (%s, %s, %s)",
            (userId, hashed_token, fecha_expiracion)
        )
        
        response.set_cookie(
            key="refreshed_token",
            value=refreshed_token,
            httponly=True,
            secure=False,
            samesite="lax",
            max_age=30*24*60*60,  # Son 30 días
            path="/auth/refresh"
        )
        
        conexion.commit()
        return {"access_token": access_token, "token_type": "bearer"}
    finally:
        cursor.close()
        conexion.close()