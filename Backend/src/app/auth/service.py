from datetime import datetime, timedelta
import secrets, hashlib
from fastapi import  HTTPException
import psycopg2
from psycopg2.errors import UniqueViolation
import bcrypt
from app.auth.security import create_access_token
from app.core.conexion import obtener_conexion

# --------------------- LOGIN --------------------- #
def loginUser(usuario: str, password: str):
    conexion = obtener_conexion()
    if conexion is None:
        raise HTTPException(status_code=500, detail="Error de conexión a la base de datos")

    cursor = conexion.cursor()
    
    try:
        cursor.execute("SELECT id, password FROM usuarios WHERE username = %s", (usuario,))
        resultado = cursor.fetchall()

        if resultado is None:
            raise HTTPException(status_code=401, detail="Usuario o contraseña incorrectos")

        hashed_password = resultado[0][1]
        userId = resultado[0][0]

        if not bcrypt.checkpw(password.encode('utf-8'), hashed_password.encode('utf-8')):
            raise HTTPException(status_code=401, detail="Usuario o contraseña incorrectos")
        
        access_token = create_access_token(str(userId))
        
        refreshed_token = secrets.token_urlsafe(64)
        hashed_token = hashlib.sha256(refreshed_token.encode('utf-8')).hexdigest()
        fecha_expiracion = datetime.now() + timedelta(days=30)

        cursor.execute(
            "INSERT INTO sesiones (id_usuario, token, fecha_expiracion) VALUES (%s, %s, %s)",
            (userId, hashed_token, fecha_expiracion)
        )
        
        conexion.commit()
        return access_token, refreshed_token
    
    finally:
        cursor.close()
        conexion.close()
        
# --------------------- REGISTRO --------------------- #
def registro_user(username: str, password: str, email: str):
    conn = obtener_conexion()
    if not conn:
        raise HTTPException(status_code=500, detail="No se pudo conectar con la base de datos")
    
    cursor = conn.cursor()
    hashed = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

    try:
        cursor.execute(
            "INSERT INTO usuarios (username, password, mail) VALUES (%s, %s, %s);",
            (username, hashed, email)
        )
        conn.commit()
    except UniqueViolation as e:
        conn.rollback()

        constraint = e.diag.constraint_name
        if constraint == "usuarios_username_key":
            raise HTTPException(status_code=409, detail="El nombre de usuario ya está en uso")

        if constraint == "usuarios_mail_key":
            raise HTTPException(status_code=410, detail="El correo electrónico ya está en uso")

        raise HTTPException(status_code=408, detail="Usuario o correo ya existente")
    except psycopg2.Error as e:
        conn.rollback()
        print("ERROR REGISTRO:", e)
        print("PGCODE:", e.pgcode)
        print("CONSTRAINT:", e.diag.constraint_name)
        raise HTTPException(status_code=400, detail=str(e))
    finally:
        cursor.close()
        conn.close()
        
# --------------------- REFRESH TOKEN --------------------- #
def refresh_token(request):
    conexion = obtener_conexion()
    if conexion is None:
        raise HTTPException(status_code=500, detail="Error de conexión a la base de datos")

    cursor = conexion.cursor()
    
    try:
        
        cookie_value = request.cookies.get("refreshed_token")

        if cookie_value is None:
            raise HTTPException(status_code=401, detail="No se encontró el token de refresco en las cookies")

        cookie_hash = hashlib.sha256(cookie_value.encode('utf-8')).hexdigest() if cookie_value else None
        
        cursor.execute(
            "SELECT id_usuario FROM sesiones WHERE token = %s AND fecha_expiracion > NOW()",
            (cookie_hash,))

        resultado = cursor.fetchone()

        if resultado is None:
            raise HTTPException(status_code=401, detail="No se encontró una sesión válida para el usuario")

        userId = resultado[0]
                
        access_token = create_access_token(str(userId))
        return access_token
    
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(status_code=500, detail="Error al refrescar el token")
    
def logout_user( userId: int):
    try:
        conexion = obtener_conexion()
        if conexion is None:
            raise HTTPException(status_code=500, detail="Error de conexión a la base de datos")

        cursor = conexion.cursor()
        
        cursor.execute(
            "DELETE FROM sesiones WHERE id_usuario = %s",
            (userId,))

        conexion.commit()
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(status_code=500, detail="Error al cerrar sesión")