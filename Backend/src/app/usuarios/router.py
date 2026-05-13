from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from app.auth.security import get_current_user
from app.usuarios.schemas import (
    HabitoUsuario, HabitoUsuarioResponse, Publicacion, PerfilUsuario, AceptarSolicitudRequest,
    ComentarioRequest, EditarHabitoRequest
)

from app.usuarios.service import (
    editar_imagen_usuario_servicio, eliminar_habito_usuario, eliminar_imagen, habito_completado_usuario, iniciar_habito_usuario,
    obtener_habitos_predefinidos, agregar_habito_usuario,
    crear_publicacion, guardar_imagen,
    obtener_habitos_usuario_servicio, obtener_imagen_usuario, obtener_perfil_me_servicio, pausar_habito_usuario,
    search_usuarios, editar_perfil_usuario_servicio, obtener_perfil_usuario_servicio, obtener_notificaciones_usuario,
    aceptar_solicitud_usuario,rechazar_solicitud, usuarios_seguidor_seguidores_servicio, toggle_seguir_usuario_servicio,
    obtener_publicaciones_habitos, like_user_service, obtener_imagen_publicacion_servicio, obtener_comentarios_service,
    publicar_comentario_servicio, editar_habito_servicio
)

router = APIRouter(
    prefix="/usuarios",
    tags=["usuarios"]
)

@router.get("/habitosPredefinidos")
def get_habitos():
    habitos = obtener_habitos_predefinidos()
    return {"habitos_predefinidos": habitos}

@router.get("/getImagenUsuario")
def get_imagen_usuario(userId: int = Depends(get_current_user)):
    url_imagen = obtener_imagen_usuario(userId)
    if url_imagen:
        return {"imagenUrl": url_imagen}
    else:
        raise HTTPException(status_code=404, detail="Imagen de usuario no encontrada")

@router.post("/crearHabito")
def agregar_habito_usuario_servicio(habito: HabitoUsuario, userId: int = Depends(get_current_user)):
    id_habito = agregar_habito_usuario(habito, userId)
    return {"mensaje": "Hábito agregado exitosamente",
            "idHabito": id_habito
            }

@router.post("/crearPublicacion")
def crear_publicacion_servicio(
    imagen: UploadFile = File(...),
    descripcion: str = Form(...), 
    ox: int = Form(...), 
    oy: int = Form(...), 
    idHabito: int = Form(...),
    tipo: str= Form(...),
    userId: int = Depends(get_current_user)
    ):
    try:
        
        publicacion = Publicacion(
            url="",
            descripcion=descripcion,
            ox=ox,
            oy=oy,
            idHabito=idHabito,
            tipo=tipo
        )
        
        if imagen:
            publicacion.url = guardar_imagen(imagen, userId, 'publicacion')  # Guardar la imagen y obtener su ruta
        
        if not publicacion.url:
            raise HTTPException(status_code=400, detail="Error al guardar la imagen")
        else:
            crear_publicacion(publicacion, userId)
            return {"mensaje": "Publicación creada exitosamente"}
    except Exception as e:
        eliminar_imagen(publicacion.url, 'publicacion')  # Elimina la imagen si ocurre un error al crear la publicación
        raise HTTPException(status_code=400, detail= str(e))
    
@router.get("/getHabitosUsuario")
def obtener_habitos_usuario(userId: int = Depends(get_current_user)):
    habitos_usuario = obtener_habitos_usuario_servicio(userId)
    return {"habitos_usuario": habitos_usuario}

@router.put("/editarHabito/{id_habito}")
def editar_habito(
    id_habito: int,
    data: EditarHabitoRequest,
    userId: int = Depends(get_current_user)
):
    editar_habito_servicio(id_habito, data, userId)
    return {"mensaje": "Hábito actualizado"}

@router.post("/iniciarHabito")
def iniciar_habito(habito: HabitoUsuarioResponse, userId: int = Depends(get_current_user)):
    # Lógica para iniciar el hábito (actualizar estado, hora de inicio, etc.)
    iniciar_habito_usuario(habito, userId)
    return {"mensaje": f"Hábito con ID {habito.id} iniciado para el usuario {userId}"}

@router.patch("/pausarHabito")
def pausar_habito(habito: HabitoUsuarioResponse, userId: int = Depends(get_current_user)):
    try:
        # Lógica para pausar el hábito (actualizar estado, calcular duración restante, etc.)
        pausar_habito_usuario(habito, userId)
        return {"mensaje": f"Hábito con ID {habito.id} pausado para el usuario {userId}"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    
@router.delete("/eliminarHabito")
def eliminar_habito(id: int, userId: int = Depends(get_current_user)):
    try:
        eliminar_habito_usuario(id, userId)
        return {"mensaje": f"Hábito con ID {id} eliminado para el usuario {userId}"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/habitoCompletado")
def habito_completado(habito: HabitoUsuarioResponse, userId: int = Depends(get_current_user)):
    try:
        habito_completado_usuario(habito, userId)
        return {"mensaje": f"Hábito con ID {habito.id} marcado como completado para el usuario {userId}"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/search")
def search(query: str, userId: int = Depends(get_current_user)):
    search_results = search_usuarios(query, userId)  # Resultados de la búsqueda
    return search_results

@router.get("/perfil/me")
def get_user_perfil(userId: int = Depends(get_current_user)):
    return obtener_perfil_me_servicio(userId) 

@router.get("/perfil/{id_usuario}")
def get_perfil(id_usuario: int | None, userId: int = Depends(get_current_user)):
    return obtener_perfil_usuario_servicio(id_usuario, userId) 

@router.put("/perfil/editarPerfil")
def editar_perfil(perfil: PerfilUsuario, userId: int = Depends(get_current_user)):
    editar_perfil_usuario_servicio(userId, perfil)
    return {"mensaje": "Perfil actualizado exitosamente"}

@router.get("/getId")
def get_id(userId: int = Depends(get_current_user)):
    return {"id": userId}

@router.put("/editarImagenUsuario")
def editar_imagen_usuario(imagen: UploadFile, userId: int = Depends(get_current_user)):
    editar_imagen_usuario_servicio(userId, imagen)
    return {"mensaje": "Imagen de perfil actualizada exitosamente"}

@router.get("/getNotificaciones")
def getNotificaciones(limit:int = 10, offset:int = 0, userId:int = Depends(get_current_user)):
    return obtener_notificaciones_usuario(userId, limit, offset)

@router.post("/toggleSeguir/{id_usuario}")
def solicitarUsuario(id_usuario: int, userId:int = Depends(get_current_user)):
    return toggle_seguir_usuario_servicio(id_usuario, userId)
    

@router.post("/aceptarSolicitud")
def aceptarSolicitud(data:AceptarSolicitudRequest, userId:int = Depends(get_current_user)):
    aceptar_solicitud_usuario(userId, data.idNotificacion)
    return {"mensaje": "Solicitud aceptada con exito"}

@router.delete("/rechazarSolicitud")
def rechazarSolicitud(id:int):
    print(id)
    rechazar_solicitud(id)
    return{"mensaje": "Solicitud rechazada"}

@router.get("/getSeguidoresSeguidos")
def seguidoresSeguidos(id:int = None, userId:int = Depends(get_current_user)):
    if not id:
        return usuarios_seguidor_seguidores_servicio(userId)
    else:
        return usuarios_seguidor_seguidores_servicio(id)
    
@router.get("/getPublicaciones")
def get_publicaciones(modo:str ="feed", idUsuario:int | None = None, limit:int = 10,offset:int=0, userId: int = Depends(get_current_user)):
    return obtener_publicaciones_habitos(userId, limit, offset, modo, idUsuario)

@router.post("/toggleLike/{id_publicacion}")
def like(id_publicacion:int, idUser: int = Depends(get_current_user)):
    return like_user_service(id_publicacion, idUser)

@router.get("/getPublicaciones/imagen/{filename}")
def obtener_imagen_publicacion(filename: str, userId: int = Depends(get_current_user)):
    return obtener_imagen_publicacion_servicio(filename, userId)

@router.get("/getComentarios")
def obtener_comentarios(idPublicacion:int, limit:int = 10, offset:int = 0,  idUser:int = Depends(get_current_user)):
    return obtener_comentarios_service(idUser, idPublicacion, limit, offset)

@router.post("/publicarComentario/{idPublicacion}")
def publicar_comentario(idPublicacion:int, data:ComentarioRequest, idUser:int = Depends(get_current_user)):
    publicar_comentario_servicio(idPublicacion, data.comentario, idUser)
    return {'mensaje':'Comentario creado con exito'}