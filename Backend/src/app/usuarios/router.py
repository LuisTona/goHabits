from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from app.auth.security import get_current_user
from app.usuarios.schemas import HabitoUsuario, Publicacion
from app.usuarios.service import (
    eliminar_imagen, obtener_habitos_predefinidos, agregar_habito_usuario, crear_publicacion, guardar_imagen, obtener_habitos_usuario_servicio
)

router = APIRouter(
    prefix="/usuarios",
    tags=["usuarios"]
)

@router.get("/habitosPredefinidos")
def get_habitos():
    habitos = obtener_habitos_predefinidos()
    return {"habitos_predefinidos": habitos}

@router.post("/crearHabito")
def agregar_habito_usuario_servicio(habito: HabitoUsuario, userId: int = Depends(get_current_user)):
    agregar_habito_usuario(habito, userId)
    return {"mensaje": "Hábito agregado exitosamente"}

@router.post("/crearPublicacion")
def crear_publicacion_servicio(imagen: UploadFile = File(...), descripcion: str = Form(...), ox: int = Form(...), oy: int = Form(...), userId: int = Depends(get_current_user)):
    try:
        
        publicacion = Publicacion(
            url="",
            descripcion=descripcion,
            ox=ox,
            oy=oy
        )
        
        if imagen:
            publicacion.url = guardar_imagen(imagen) 
        
        if not publicacion.url:
            raise HTTPException(status_code=400, detail="Error al guardar la imagen")
        else:
            crear_publicacion(publicacion, userId)
            return {"mensaje": "Publicación creada exitosamente"}
    except Exception as e:
        eliminar_imagen(publicacion.url)  # Elimina la imagen si ocurre un error al crear la publicación
        raise HTTPException(status_code=400, detail="Error al crear la publicación")
    
@router.get("/getHabitosUsuario")
def obtener_habitos_usuario(userId: int = Depends(get_current_user)):
    habitos_usuario = obtener_habitos_usuario_servicio(userId)
    return {"habitos_usuario": habitos_usuario}