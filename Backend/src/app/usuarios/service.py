from fastapi import HTTPException, UploadFile
from pathlib import Path
from app.core.conexion import obtener_conexion
from PIL import Image
import os
import uuid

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

        return habitos
    finally:
        cursor.close()
        conexion.close()

def agregar_habito_usuario(habito, userId: int):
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
        raise HTTPException(status_code=500, detail=str(e))
    
def crear_publicacion(publicacion, userId: int):
    try:
        conexion = obtener_conexion()
        cursor = conexion.cursor()
        
        consulta = "INSERT INTO publicaciones (id_usuario, contenido, url_imagen, me_gusta, comentarios, ox, oy) VALUES (%s, %s, %s, %s, %s, %s, %s)"
        cursor.execute(consulta, (userId, publicacion.descripcion, publicacion.url, 0, 0, publicacion.ox, publicacion.oy))
        
        conexion.commit()
        cursor.close()
        conexion.close()
        
        return {"mensaje": "Publicación creada exitosamente"}
    except Exception as e:
        raise HTTPException(status_code=400, detail="Error al crear la publicación")
    
def guardar_imagen(imagen: UploadFile):
    BASE_DIR = Path(__file__).resolve().parents[3]
    UPLOAD_DIR = BASE_DIR / "uploads"
    try:
        with Image.open(imagen.file) as img:
            if img.format.lower() not in ["jpeg", "png", "gif", "bmp", "webp"]:
                raise HTTPException(status_code=400, detail="Formato de imagen no soportado")

            if imagen.content_type not in ["image/jpeg", "image/png", "image/webp", "image/gif", "image/bmp"]:
                raise HTTPException(status_code=400, detail="Tipo de archivo no válido")
                        
        nombre_archivo = f"{uuid.uuid4()}_username.webp"
        ruta_guardado = os.path.join(UPLOAD_DIR, nombre_archivo)
        file = Image.open(imagen.file)
        
        if file.mode in ("RGBA", "P"):
            file = file.convert("RGB")
        
        file.save(ruta_guardado, "WEBP", quality=80)
        return f"/uploads/{nombre_archivo}"
    except Exception as e:
        raise HTTPException(status_code=400, detail="Error al guardar la imagen")

def eliminar_imagen(ruta_imagen: str):
    BASE_DIR = Path(__file__).resolve().parents[3]
    UPLOAD_DIR = BASE_DIR / "uploads"
    ruta_completa = os.path.join(UPLOAD_DIR, os.path.basename(ruta_imagen))
    try:
        if os.path.exists(ruta_completa):
            os.remove(ruta_completa)
        else:
            raise HTTPException(status_code=404, detail="Imagen no encontrada para eliminar")
    except Exception as e:
        raise HTTPException(status_code=400, detail="Error al eliminar la imagen")