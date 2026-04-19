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
        
        consulta = "INSERT INTO usuarios_habitos (id_usuario, habito, personalizado, notificaciones, frecuencia, objetivo, tiempo, dias_completados) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)"
        cursor.execute(consulta, (userId, habito.nombre, habito.personalizado, habito.notificaciones, habito.frecuencia, habito.goal, habito.tiempo, 0))
        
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
    UPLOAD_DIR = BASE_DIR / "uploads_private"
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
        return f"/uploads_private/{nombre_archivo}"
    except Exception as e:
        raise HTTPException(status_code=400, detail="Error al guardar la imagen")

def eliminar_imagen(ruta_imagen: str):
    BASE_DIR = Path(__file__).resolve().parents[3]
    UPLOAD_DIR = BASE_DIR / "uploads_private"
    ruta_completa = os.path.join(UPLOAD_DIR, os.path.basename(ruta_imagen))
    try:
        if os.path.exists(ruta_completa):
            os.remove(ruta_completa)
        else:
            raise HTTPException(status_code=404, detail="Imagen no encontrada para eliminar")
    except Exception as e:
        raise HTTPException(status_code=400, detail="Error al eliminar la imagen")
    
def obtener_habitos_usuario_servicio(userId: int):
    try:
        conexion = obtener_conexion()
        cursor = conexion.cursor()
        consulta = """
        SELECT 
            UH.id, UH.habito AS nombre, UH.dias_completados AS diasCompletados, UH.ultima_fecha_completado AS completadoHoy, UH.fecha_creacion,
            UH.estado, UH.inicio_habito AS horaInicio, UH.tiempo AS duracionHabito, UH.duracion_restante AS duracionRestante,
            RH.completado,
            IA.imagen_url AS urlImagen, ISG.num_dias AS siguiente_nivel 
        FROM usuarios_habitos UH
        LEFT JOIN registros_habitos RH 
            ON UH.id = RH.id_usuario_habito
        LEFT JOIN insignias IA
            ON IA.num_dias = (
                SELECT MAX(i1.num_dias)
                FROM insignias i1
                WHERE i1.num_dias <= UH.dias_completados
            )
        LEFT JOIN insignias ISG
            ON ISG.num_dias = (
                SELECT MIN(i2.num_dias)
                FROM insignias i2
                WHERE i2.num_dias > UH.dias_completados
            )
        WHERE UH.id_usuario = %s
        """
        cursor.execute(consulta, (userId,))
        resultados = cursor.fetchall()

        habitos_usuario = []
        for fila in resultados:
            habito = {
                "id": fila[0],
                "nombre": fila[1],
                "diasCompletados": fila[2],
                "completadoHoy": fila[3],
                "fechaCreacion": fila[4],
                "estado": fila[5],
                "horaInicio": fila[6],
                "duracionHabito": fila[7],
                "duracionRestante": fila[8],
                "completado": fila[9],
                "urlImagen": fila[10],
                "siguienteNivel": fila[11]
            }
            habitos_usuario.append(habito)

        return habitos_usuario
    except Exception as e:
        print("Error al obtener hábitos del usuario:", str(e))
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        cursor.close()
        conexion.close()

def iniciar_habito_usuario(habito, userId: int):
    try:
        conexion = obtener_conexion()
        cursor = conexion.cursor()
        
        consulta = "UPDATE usuarios_habitos SET estado = 'enProgreso', inicio_habito = NOW() WHERE id = %s AND id_usuario = %s"
        cursor.execute(consulta, (habito.id, userId))
        
        conexion.commit()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        cursor.close()
        conexion.close()

def pausar_habito_usuario(habito, userId: int):
    try:
        conexion = obtener_conexion()
        cursor = conexion.cursor()
        
        consulta = "UPDATE usuarios_habitos SET estado = 'pausado', duracion_restante = %s WHERE id = %s AND id_usuario = %s"
        cursor.execute(consulta, (habito.duracionRestante, habito.id, userId))
        conexion.commit()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        cursor.close()
        conexion.close()
        
def eliminar_habito_usuario(id: int, userId: int):
    try:
        conexion = obtener_conexion()
        cursor = conexion.cursor()
        
        consulta = "DELETE FROM usuarios_habitos WHERE id = %s AND id_usuario = %s"
        cursor.execute(consulta, (id, userId))
        
        conexion.commit()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        cursor.close()
        conexion.close()