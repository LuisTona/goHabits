from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo
import bcrypt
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

def obtener_imagen_usuario(id_usuario: int):
    try:
        conexion = obtener_conexion()
        cursor = conexion.cursor()
        consulta = "SELECT url_imagen FROM usuarios WHERE id = %s"
        cursor.execute(consulta, (id_usuario,))
        resultado = cursor.fetchone()

        if resultado and resultado[0]:
            return resultado[0]
        else:
            return None
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        cursor.close()
        conexion.close()

def obtener_nombre_usuario(id_usuario: int):
    try:
        conexion = obtener_conexion()
        cursor = conexion.cursor()
        consulta = "SELECT username FROM usuarios WHERE id = %s"
        cursor.execute(consulta, (id_usuario,))
        resultado = cursor.fetchone()

        if resultado and resultado[0]:
            return resultado[0]
        else:
            return None
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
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
    
def guardar_imagen(imagen: UploadFile, id_usuario: int = None):
    BASE_DIR = Path(__file__).resolve().parents[3]
    UPLOAD_DIR = BASE_DIR / "uploads_private"
    try:
        userName = obtener_nombre_usuario(id_usuario)
                  
        with Image.open(imagen.file) as img:
            if img.format.lower() not in ["jpeg", "png", "gif", "bmp", "webp"]:
                raise HTTPException(status_code=400, detail="Formato de imagen no soportado")

            if imagen.content_type not in ["image/jpeg", "image/png", "image/webp", "image/gif", "image/bmp"]:
                raise HTTPException(status_code=400, detail="Tipo de archivo no válido")
                        
        nombre_archivo = f"{uuid.uuid4()}_{userName}.webp"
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
        semana_actual = obtener_semana_actual()
        consulta = """
        SELECT 
            UH.id, UH.habito AS nombre, UH.dias_completados AS diasCompletados, UH.ultima_fecha_completado AS completadoHoy, UH.fecha_creacion,
            UH.estado, UH.inicio_habito AS horaInicio, UH.tiempo AS duracionHabito, UH.duracion_restante AS duracionRestante, UH.frecuencia,
            RH.completado,
            IA.imagen_url AS urlImagen, ISG.num_dias AS siguiente_nivel 
        FROM usuarios_habitos UH
        LEFT JOIN registros_habitos RH 
            ON UH.id = RH.id_usuario_habito
            AND RH.semana_inicio = %s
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
        cursor.execute(consulta, (semana_actual,userId))
        resultados = None
        resultados = cursor.fetchall()

        habitos_usuario = []
        for fila in resultados:
            habito = {
                "id": fila[0],
                "nombre": fila[1],
                "diasCompletados": fila[2],
                "completadoHoy": es_hoy(fila[3]),
                "fechaCreacion": fila[4],
                "estado": fila[5],
                "horaInicio": fila[6],
                "duracionHabito": fila[7],
                "duracionRestante": fila[8],
                "frecuencia": fila[9],
                "completado": fila[10],
                "urlImagen": fila[11],
                "siguienteNivel": fila[12]
            }
            habitos_usuario.append(habito)
            
        return habitos_usuario
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        cursor.close()
        conexion.close()

def iniciar_habito_usuario(habito, userId: int):
    try:
        conexion = obtener_conexion()
        cursor = conexion.cursor()
        registro_semanal_habito_usuario(cursor, habito.id)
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
        consulta = "DELETE FROM registros_habitos WHERE id_usuario_habito = %s"
        cursor.execute(consulta, (id,))
        consulta = "DELETE FROM usuarios_habitos WHERE id = %s AND id_usuario = %s"
        cursor.execute(consulta, (id, userId))
        
        conexion.commit()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        cursor.close()
        conexion.close()

def habito_completado_usuario(habito, userId: int):
    try:
        conexion = obtener_conexion()
        cursor = conexion.cursor()
        semana_actual = obtener_semana_actual()
        registro_semanal_habito_usuario(cursor, habito.id)
        consulta = "UPDATE usuarios_habitos SET estado = 'completado', dias_completados = dias_completados + 1, ultima_fecha_completado = NOW(), duracion_restante = tiempo WHERE id = %s AND id_usuario = %s"
        cursor.execute(consulta, (habito.id, userId))
        
        consulta_registro = "UPDATE registros_habitos SET veces_completado = veces_completado + 1 WHERE id_usuario_habito = %s AND semana_inicio = %s"
        cursor.execute(consulta_registro, (habito.id, semana_actual))
        habito_completado_semanal_usuario(cursor, habito.id)
        conexion.commit()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        cursor.close()
        conexion.close()

def registro_semanal_habito_usuario(cursor, id_habito_usuario: int):
    semana_actual = obtener_semana_actual()
    try:
        cursor.execute("""
                    SELECT id
                    FROM registros_habitos
                    WHERE id_usuario_habito = %s
                    AND semana_inicio = %s
                    """, (id_habito_usuario, semana_actual))
        registro = cursor.fetchone()
        if not registro:
            cursor.execute("""
                        INSERT INTO registros_habitos (id_usuario_habito, semana_inicio, veces_completado, completado)
                        VALUES (%s, %s, %s, %s)
                        ON CONFLICT (id_usuario_habito, semana_inicio) 
                        DO NOTHING
                        """, (id_habito_usuario, semana_actual, 0, False))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

def es_hoy(fecha_iso:str):
    if fecha_iso is None:
        return False
    
    fecha_local = fecha_iso.astimezone(ZoneInfo("Europe/Madrid"))

    return fecha_local.date() == datetime.now(ZoneInfo("Europe/Madrid")).date()

def obtener_semana_actual():
    # Obtener la fecha del lunes de la semana actual
    hoy = date.today()
    return hoy - timedelta(days=hoy.weekday())

def habito_completado_semanal_usuario(cursor,id: int):
    try:
        semana_actual = obtener_semana_actual()
        # Obtener el número de veces que se ha completado el hábito esta semana
        consulta_registro_habitos = "SELECT veces_completado FROM registros_habitos WHERE id_usuario_habito = %s AND semana_inicio = %s"
        cursor.execute(consulta_registro_habitos, (id, semana_actual))
        resultado_registro = cursor.fetchone()

        # Obtener el objetivo del hábito para esta semana
        consulta_meta_habito = "SELECT objetivo, frecuencia FROM usuarios_habitos WHERE id = %s"
        cursor.execute(consulta_meta_habito, (id,))
        resultado_meta = cursor.fetchone()

        if resultado_registro and resultado_meta:
            veces_completado = resultado_registro[0]
            objetivo = resultado_meta[0]
            frecuencia = resultado_meta[1]
            
            if frecuencia == "diario" and veces_completado >= 7:
                # Si el hábito es diario y se ha completado 7 veces en la semana, marcar el registro como completado
                consulta_actualizar_registro = "UPDATE registros_habitos SET completado = true WHERE id_usuario_habito = %s AND semana_inicio = %s"
                cursor.execute(consulta_actualizar_registro, (id, semana_actual))
            elif (frecuencia == 'semanal' or frecuencia == 'mensual') and veces_completado >= objetivo:
                # Si el número de veces completado es mayor o igual al objetivo, marcar el registro como completado
                consulta_actualizar_registro = "UPDATE registros_habitos SET completado = true WHERE id_usuario_habito = %s AND semana_inicio = %s"
                cursor.execute(consulta_actualizar_registro, (id, semana_actual))
            elif frecuencia not in ["diario", "semanal", "mensual"]:    
                raise HTTPException(status_code=400, detail="Frecuencia de hábito no válida")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

def search_usuarios(query: str):
    try:
        conexion = obtener_conexion()
        cursor = conexion.cursor()
        query =query.strip()
        consulta = """
            SELECT id, username 
            FROM usuarios 
            WHERE username ILIKE %s
            ORDER BY 
                CASE 
                    WHEN username ILIKE %s THEN 0
                    WHEN username ILIKE %s THEN 1
                    ELSE 2
                END,
                username
            """
        cursor.execute(consulta, (f"{query}%",query, f"%{query}%"))
        resultados = cursor.fetchall()

        usuarios_encontrados = []
        for fila in resultados:
            usuario = {
                "id": fila[0],
                "username": fila[1],
            }
            usuarios_encontrados.append(usuario)

        return usuarios_encontrados
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:        
        cursor.close()
        conexion.close()

def obtener_perfil_usuario_servicio(id_usuario: int):
    try:
        conexion = obtener_conexion()
        cursor = conexion.cursor()
        consulta = "SELECT username, mail, url_imagen, surname, nacimiento,telefono, direccion FROM usuarios WHERE id = %s"
        cursor.execute(consulta, (id_usuario,))
        resultado = cursor.fetchone()

        if resultado:
            perfil_usuario = {
                "username": resultado[0],
                "mail": resultado[1],
                "imagenUrl": resultado[2],
                "surname": resultado[3],
                "nacimiento": resultado[4],
                "telefono": resultado[5],
                "direccion": resultado[6]
            }
            return perfil_usuario
        else:
            raise HTTPException(status_code=404, detail="Usuario no encontrado")
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        cursor.close()
        conexion.close()
        
def editar_perfil_usuario_servicio(id_usuario: int, perfil):
    try:
        conexion = obtener_conexion()
        cursor = conexion.cursor()
        if perfil.oldContraseña and perfil.newContraseña:
            
            consulta_contraseña = "SELECT password FROM usuarios WHERE id = %s"
            cursor.execute(consulta_contraseña, (id_usuario,))
            hashed_password = cursor.fetchone()

            
            if not bcrypt.checkpw(perfil.oldContraseña.encode('utf-8'), hashed_password[0].encode('utf-8')):
                raise HTTPException(status_code=401, detail="Usuario o contraseña incorrectos")
            else:
                new_hashed_password = bcrypt.hashpw(perfil.newContraseña.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
                consulta_actualizar_contraseña = "UPDATE usuarios SET password = %s WHERE id = %s"
                cursor.execute(consulta_actualizar_contraseña, (new_hashed_password, id_usuario))
        
        consulta = "UPDATE usuarios SET mail = %s, surname = %s, nacimiento = %s, telefono = %s, direccion = %s WHERE id = %s"
        cursor.execute(consulta, (perfil.correo, perfil.apellido, perfil.nacimiento, perfil.telefono, perfil.direccion, id_usuario))
        conexion.commit()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        cursor.close()
        conexion.close()

def editar_imagen_usuario_servicio(id_usuario: int, imagen: UploadFile):
    try:
        guardar_imagen(imagen, id_usuario)  # Verificar que la imagen se puede guardar antes de eliminar la anterior
        conexion = obtener_conexion()
        cursor = conexion.cursor()
        
        ruta_imagen = guardar_imagen(imagen, id_usuario)  # Guardar la nueva imagen y obtener su ruta
        
        consulta_obtener_imagen = "SELECT url_imagen FROM usuarios WHERE id = %s"
        cursor.execute(consulta_obtener_imagen, (id_usuario,))
        resultado = cursor.fetchone()
        
        if resultado and resultado[0]:
            eliminar_imagen(resultado[0])
        
        consulta_actualizar_imagen = "UPDATE usuarios SET url_imagen = %s WHERE id = %s"
        cursor.execute(consulta_actualizar_imagen, (ruta_imagen, id_usuario))
        
        conexion.commit()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        cursor.close()
        conexion.close()