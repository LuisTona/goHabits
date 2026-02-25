from src.conexion import obtener_conexion
from fastapi import APIRouter, HTTPException, Request, Response, Depends
from src.auth.auth import create_access_token, get_current_user
import hashlib

router = APIRouter(
    prefix="/auth/refresh",
    tags=["refresh"]
)

@router.post("/")
def refresh_token(request: Request):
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
        return {"access_token": access_token, "token_type": "bearer"}
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error al refrescar el token: {e}")
        raise HTTPException(status_code=500, detail=str(e))