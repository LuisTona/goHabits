from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo
import bcrypt
from fastapi import HTTPException, UploadFile
from fastapi.responses import FileResponse
from pathlib import Path
from app.core.conexion import obtener_conexion
from PIL import Image
import os
import uuid
from psycopg2.errors import UniqueViolation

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
            return ''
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
        consulta = """
        INSERT INTO usuarios_habitos (
            id_usuario,
            habito,
            personalizado,
            notificaciones,
            frecuencia,
            objetivo,
            tiempo,
            dias_completados
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        RETURNING id
        """
        cursor.execute(
            consulta,
            (
                userId,
                habito.nombre, 
                habito.personalizado, 
                habito.notificaciones, 
                habito.frecuencia, 
                habito.goal, 
                habito.tiempo, 
                0
            )
        )
        id_habito = cursor.fetchone()[0]
        
        conexion.commit()
        
        return id_habito
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        cursor.close()
        conexion.close()
    
def crear_publicacion(publicacion, userId: int):
    try:
        conexion = obtener_conexion()
        cursor = conexion.cursor()
        validar_usuario_habito(userId, publicacion.idHabito, cursor)
        
        consulta = """
                    INSERT INTO publicaciones 
                    (
                        id_usuario,
                        id_usuario_habito,
                        tipo,
                        contenido,
                        url_imagen,
                        me_gusta,
                        comentarios,
                        ox,
                        oy
                    ) 
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)"""
        cursor.execute(
            consulta, 
            (
                userId,
                publicacion.idHabito,
                publicacion.tipo,
                publicacion.descripcion,
                publicacion.url,
                0,
                0,
                publicacion.ox,
                publicacion.oy
            )
        )
        
        conexion.commit()
        cursor.close()
        conexion.close()
        
        return {"mensaje": "Publicación creada exitosamente"}
    except Exception as e:
        print(e)
        raise HTTPException(status_code=400, detail="Error al crear la publicación")

def validar_usuario_habito(idUser, idHabito, cursor):
    cursor.execute("""
        SELECT id
        FROM usuarios_habitos
        WHERE id = %s
        AND id_usuario = %s
    """, (idHabito, idUser))

    if cursor.fetchone() is None:
        raise HTTPException(status_code=403, detail="No puedes publicar sobre este hábito")
    return
  
def guardar_imagen(imagen: UploadFile, id_usuario: int = None, action:str= None):
    if action == "publicacion":
        BASE_DIR = Path(__file__).resolve().parents[3]
        UPLOAD_DIR = BASE_DIR / "uploads_private"
    elif action == "perfil":
        BASE_DIR = Path(__file__).resolve().parents[3]
        UPLOAD_DIR = BASE_DIR / "uploads_public/perfiles"
    else:
        raise HTTPException(status_code=400, detail="Acción no válida para guardar la imagen")
    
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
        if action == "publicacion":
            return nombre_archivo
        elif action == "perfil":
            return f"/uploads/perfiles/{nombre_archivo}"
    except Exception as e:
        raise HTTPException(status_code=400, detail="Error al guardar la imagen")

def eliminar_imagen(ruta_imagen: str, action:str=None):
    if action == "publicacion":
        BASE_DIR = Path(__file__).resolve().parents[3]
        UPLOAD_DIR = BASE_DIR / "uploads_private"
    elif action == "perfil":
        BASE_DIR = Path(__file__).resolve().parents[3]
        UPLOAD_DIR = BASE_DIR / "uploads_public/perfiles"
    else:
        raise HTTPException(status_code=400, detail="Acción no válida para guardar la imagen")
    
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
            RH.completado, RH.veces_completado AS vecesCompletado, UH.objetivo,
            IA.imagen_url AS urlImagen, ISG.num_dias AS siguiente_nivel, UH.notificaciones 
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
        WHERE UH.id_usuario = %s AND UH.estado != 'delete'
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
                "vecesCompletado": fila[11],
                "objetivo": fila[12],
                "urlImagen": fila[13],
                "siguienteNivel": fila[14],
                "notificaciones": fila[15]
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
        # consulta = "DELETE FROM registros_habitos WHERE id_usuario_habito = %s"
        # cursor.execute(consulta, (id,))
        consulta = "UPDATE usuarios_habitos SET estado = 'delete' WHERE id= %s AND id_usuario = %s" 
        # "DELETE FROM usuarios_habitos WHERE id = %s AND id_usuario = %s"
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

def search_usuarios(query: str, idUser: int):
    try:
        conexion = obtener_conexion()
        cursor = conexion.cursor()
        query =query.strip()
        consulta = """
            SELECT id, username, url_imagen
            FROM usuarios 
            WHERE username ILIKE %s
            AND id != %s
            ORDER BY 
                CASE 
                    WHEN username ILIKE %s THEN 0
                    WHEN username ILIKE %s THEN 1
                    ELSE 2
                END,
                username
            """
        cursor.execute(consulta, (f"{query}%",idUser, f"{query}%", f"%{query}%"))
        resultados = cursor.fetchall()

        usuarios_encontrados = []
        for fila in resultados:
            usuario = {
                "id": fila[0],
                "username": fila[1],
                "imagenUrl": fila[2]
            }
            usuarios_encontrados.append(usuario)

        return usuarios_encontrados
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:        
        cursor.close()
        conexion.close()

def obtener_perfil_me_servicio(id_usuario: int):
    try:
        conexion = obtener_conexion()
        cursor = conexion.cursor()
        consulta = "SELECT username, mail, url_imagen, surname, nacimiento,telefono, direccion, privacy FROM usuarios WHERE id = %s"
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
                "direccion": resultado[6],
                'privacy': resultado[7]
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
        if perfil.oldContraseña and perfil.newContrasena:
            
            consulta_contraseña = "SELECT password FROM usuarios WHERE id = %s"
            cursor.execute(consulta_contraseña, (id_usuario,))
            hashed_password = cursor.fetchone()
            
            if not bcrypt.checkpw(perfil.oldContraseña.encode('utf-8'), hashed_password[0].encode('utf-8')):
                raise HTTPException(status_code=401, detail="Usuario o contraseña incorrectos")
            else:
                new_hashed_password = bcrypt.hashpw(perfil.newContrasena.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
                consulta_actualizar_contraseña = "UPDATE usuarios SET password = %s WHERE id = %s"
                cursor.execute(consulta_actualizar_contraseña, (new_hashed_password, id_usuario))
        
        consulta = "UPDATE usuarios SET username = %s, mail = %s, surname = %s, nacimiento = %s, telefono = %s, direccion = %s, privacy = %s WHERE id = %s"
        cursor.execute(consulta, (perfil.nombre, perfil.correo, perfil.apellido, perfil.nacimiento, perfil.telefono, perfil.direccion, perfil.privacidad, id_usuario))
        conexion.commit()
    except UniqueViolation as e:
        conexion.rollback()

        constraint = e.diag.constraint_name
        if constraint == "usuarios_username_key":
            raise HTTPException(status_code=409, detail="El nombre de usuario ya está en uso")

        if constraint == "usuarios_mail_key":
            raise HTTPException(status_code=409, detail="El correo electrónico ya está en uso")

        raise HTTPException(status_code=408, detail="Usuario o correo ya existente")
    except Exception as e:
        conexion.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        cursor.close()
        conexion.close()

def editar_imagen_usuario_servicio(id_usuario: int, imagen: UploadFile):
    try:
        conexion = obtener_conexion()
        cursor = conexion.cursor()
        
        consulta_obtener_imagen = "SELECT url_imagen FROM usuarios WHERE id = %s"
        cursor.execute(consulta_obtener_imagen, (id_usuario,))
        resultado = cursor.fetchone()
        
        ruta_imagen = guardar_imagen(imagen, id_usuario, 'perfil')  # Guardar la nueva imagen y obtener su ruta
        if not ruta_imagen:
            raise HTTPException(status_code=400, detail="Error al guardar la nueva imagen")
        
        
        if resultado and resultado[0]:
            eliminar_imagen(resultado[0], 'perfil')
        
        consulta_actualizar_imagen = "UPDATE usuarios SET url_imagen = %s WHERE id = %s"
        cursor.execute(consulta_actualizar_imagen, (ruta_imagen, id_usuario))
        
        conexion.commit()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        cursor.close()
        conexion.close()
        
def obtener_perfil_usuario_servicio(id_usuario:int, userId:int):
    try:
        conexion = obtener_conexion()
        cursor = conexion.cursor()
        cursor.execute("""
            SELECT id, username, url_imagen, privacy
            FROM usuarios
            WHERE id = %s
        """, (id_usuario,))

        usuario = cursor.fetchone()

        if usuario is None:
            raise HTTPException(status_code=404, detail="Usuario no encontrado")

        es_privado = usuario[3]

        sigue_usuario = False
        estado_relacion = obtener_estado_relacion(cursor, id_usuario, userId)
        
        if es_privado and id_usuario != userId:
            cursor.execute("""
                SELECT 1
                FROM seguidores
                WHERE id_usuario = %s
                AND id_seguidor = %s
            """, (id_usuario, userId))

            sigue_usuario = cursor.fetchone() is not None

            if not sigue_usuario:
                return {
                    "id": usuario[0],
                    "username": usuario[1],
                    "imagenUrl": usuario[2],
                    "privacy": usuario[3],
                    "estadoRelacion": estado_relacion,
                    "publicaciones": []
                }
        cursor.execute("""
            SELECT 
                id,
                contenido,
                me_gusta,
                comentarios,
                ox,
                oy,
                url_imagen,
                fecha_creacion
            FROM publicaciones
            WHERE id_usuario = %s
            ORDER BY fecha_creacion DESC
        """, (id_usuario,))

        publicaciones = cursor.fetchall()

        return {
            "id": usuario[0],
            "username": usuario[1],
            "imagenUrl": usuario[2],
            "privacy": usuario[3],
            "estadoRelacion": estado_relacion,
            "publicaciones": [
                {
                    "id": p[0],
                    "contenido": p[1],
                    "meGusta": p[2],
                    "comentarios": p[3],
                    "ox": p[4],
                    "oy": p[5],
                    "imagenUrl": p[6],
                    "fechaCreacion": p[7]
                }
                for p in publicaciones
            ]
        }
    except Exception as e:
        raise HTTPException(status_code=500,detail=str(e))
    finally:
        cursor.close()
        conexion.close()

def obtener_estado_relacion(cursor, id_usuario_perfil: int, userId: int):
    if id_usuario_perfil == userId:
        return "yo"

    # ¿ya lo sigue?
    cursor.execute("""
        SELECT 1
        FROM seguidores
        WHERE id_usuario = %s
        AND id_seguidor = %s
    """, (id_usuario_perfil, userId))

    if cursor.fetchone() is not None:
        return "siguiendo"

    # ¿tiene solicitud pendiente?
    cursor.execute("""
        SELECT 1
        FROM notificaciones
        WHERE id_usuario_destino = %s
        AND id_usuario_origen = %s
        AND tipo = 'solicitud-seguimiento'
    """, (id_usuario_perfil, userId))

    if cursor.fetchone() is not None:
        return "pendiente"

    return "no_sigue"

def toggle_seguir_usuario_servicio(id_usuario_destino:int, userId:int):
    if(id_usuario_destino == userId):
        raise HTTPException(status_code=401, detail=str(e))
    
    conn = obtener_conexion()
    cursor = conn.cursor()
    
    try:
        es_privado = False
        cursor.execute("SELECT privacy FROM usuarios WHERE id = %s", (id_usuario_destino,))
        es_privado = cursor.fetchone()[0]
                # comprobar si ya lo sigue
        cursor.execute("""
            SELECT 1
            FROM seguidores
            WHERE id_usuario = %s
            AND id_seguidor = %s
        """, (id_usuario_destino, userId))
        ya_sigue = cursor.fetchone()
        if ya_sigue:
            cursor.execute("""
                DELETE FROM seguidores
                WHERE id_usuario = %s
                AND id_seguidor = %s
            """, (id_usuario_destino, userId))
            
            cursor.execute("""
                DELETE FROM notificaciones
                WHERE id_usuario_destino = %s
                AND id_usuario_origen = %s
            """, (id_usuario_destino, userId))
            
            conn.commit()

            return {
                "estadoRelacion": "no_sigue",
                "mensaje": "Has dejado de seguir al usuario"
            }
        
        # comprobar si solicitud pendiente
        cursor.execute("""
            SELECT id
            FROM notificaciones
            WHERE id_usuario_destino = %s
            AND id_usuario_origen = %s
            AND tipo = 'solicitud-seguimiento'
        """, (id_usuario_destino, userId))

        solicitud = cursor.fetchone()

        if solicitud is not None:
            cursor.execute("""
                DELETE FROM notificaciones
                WHERE id = %s
            """, (solicitud[0],))

            conn.commit()

            return {
                "estadoRelacion": "no_sigue",
                "mensaje": "Solicitud cancelada"
            }
            
        # si es privado, crear solicitud
        if es_privado:
            cursor.execute("""
                INSERT INTO notificaciones (
                    id_usuario_destino,
                    id_usuario_origen,
                    tipo
                )
                VALUES (%s, %s, %s)
            """, (
                id_usuario_destino,
                userId,
                "solicitud-seguimiento"
            ))

            conn.commit()

            return {
                "estadoRelacion": "pendiente",
                "mensaje": "Solicitud enviada"
            }
        seguimiento_creado = seguir_usuario(id_usuario_destino, userId, cursor)
        
        if seguimiento_creado:
            cursor.execute("""
                INSERT INTO notificaciones (
                    id_usuario_destino,
                    id_usuario_origen,
                    tipo
                )
                VALUES (%s, %s, %s)
            """, (
                id_usuario_destino,
                userId,
                "follow"
            ))

        conn.commit()

        return {
            "estadoRelacion": "siguiendo",
            "mensaje": "Ahora sigues a este usuario"
        }
        
    except HTTPException:
        conn.rollback()
        raise

    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=500, detail=str(e))

    finally:
        cursor.close()
        conn.close()

def obtener_notificaciones_usuario(id:int, limit:int, offset: int):
    conexion = obtener_conexion()
    cursor = conexion.cursor()
    
    try:
        consulta_notificaciones = """
                        SELECT 
                            N.id,
                            N.tipo,
                            N.fecha_creacion,
                            U.username AS usuario_origen
                        FROM notificaciones N
                        JOIN usuarios U
                            ON U.id = N.id_usuario_origen
                        WHERE N.id_usuario_destino = %s
                        ORDER BY N.fecha_creacion DESC
                        LIMIT %s OFFSET %s
                       """
        cursor.execute(consulta_notificaciones, (id, limit, offset,))
        filas = cursor.fetchall()
        
        return {
            "notificaciones":[
                {
                    "id":f[0],
                    "tipo":f[1],
                    "fechaCreacion":f[2],
                    "usuarioOrigen":f[3]
                }
                for f in filas
            ]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        cursor.close()
        conexion.close()

def aceptar_solicitud_usuario(id_user, id_notificacion):
    conn = obtener_conexion()
    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            SELECT id_usuario_origen
            FROM notificaciones 
            WHERE id = %s
        """, (id_notificacion,))

        resultado = cursor.fetchone()
        if resultado is None:
            raise HTTPException(status_code=404, detail="Notificación no encontrada")

        id_user_seguidor = resultado[0]

        seguimiento_creado = seguir_usuario(id_user, id_user_seguidor, cursor=cursor)

        cursor.execute("""
                        DELETE FROM notificaciones WHERE id = %s
                    """, (id_notificacion,))
        
        if seguimiento_creado:
            cursor.execute("""
                INSERT INTO notificaciones (id_usuario_destino, id_usuario_origen, tipo)
                VALUES (%s, %s, %s)
            """, (id_user,id_user_seguidor,'follow'))
            
        conn.commit()
        
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    
    finally:
        cursor.close()
        conn.close()

def rechazar_solicitud(id_notificacion):
    conn = obtener_conexion()
    cursor = conn.cursor()
    try:
        cursor.execute("""
                        DELETE FROM notificaciones WHERE id = %s
                       """,(id_notificacion,))
        conn.commit()
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=500,detail=str(e))
    finally:
        cursor.close()
        conn.close()

def seguir_usuario(id_usuario_receptor:int, id_usuario_seguidor:int, cursor=None) -> bool:
    cerrar_conexion = False
    
    if cursor is None:
        conn = obtener_conexion()
        cursor = conn.cursor()
        cerrar_conexion=True
    else:
        conn=None
    
    try:
        cursor.execute("""
            INSERT INTO seguidores (id_usuario, id_seguidor)
            VALUES (%s, %s)
            ON CONFLICT (id_usuario, id_seguidor)
            DO NOTHING
            RETURNING id
        """, (id_usuario_receptor, id_usuario_seguidor))
        
        resultado = cursor.fetchone()
        
        if cerrar_conexion:
            conn.commit()
            
        return resultado is not None
    
    except Exception as e:
        if cerrar_conexion:
            conn.rollback()
        raise HTTPException(status_code=500, detail=str(e))

    finally:
        if cerrar_conexion:
            cursor.close()
            conn.close()

def usuarios_seguidor_seguidores_servicio(id:int):
    conn = obtener_conexion()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            SELECT
                (
                    SELECT COUNT(*)
                    FROM seguidores
                    WHERE id_usuario = %s
                ) AS seguidores,

                (
                    SELECT COUNT(*)
                    FROM seguidores
                    WHERE id_seguidor = %s
                ) AS seguidos
        """, (id, id))

        resultado = cursor.fetchone()

        return {
            "seguidores": resultado[0],
            "seguidos": resultado[1]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    finally:
        cursor.close()
        conn.close()
def obtener_publicaciones_habitos(userId:int, limit:int, offset:int, modo:str = "feed", idUsuario:int | None = None):
    conn = obtener_conexion()
    cursor = conn.cursor()
    try:
        if modo == "perfil":
            id_objetivo = idUsuario if idUsuario is not None else userId
            where_sql = "P.id_usuario = %s"
            params_where = [id_objetivo]
        else:
            where_sql = """
                P.id_usuario = %s
                OR P.id_usuario IN (
                    SELECT S.id_usuario
                    FROM seguidores S
                    WHERE S.id_seguidor = %s
                )
            """
            params_where = [userId, userId]    
            
        consultar_publicaciones = f"""
                                   SELECT
                                        P.id,
                                        P.id_usuario,
                                        U.username,
                                        U.url_imagen AS imagen_usuario,
                                        UH.habito AS nombre_habito,
                                        IA.imagen_url AS imagen_nivel,
                                        P.contenido,
                                        P.url_imagen AS imagen_publicacion,
                                        P.me_gusta,
                                        P.comentarios,
                                        P.ox,
                                        P.oy,
                                        P.tipo,
                                        P.fecha_creacion,
                                        CASE 
                                            WHEN LP.id_usuario IS NULL THEN false
                                            ELSE true
                                        END AS liked_by_me
                                    FROM publicaciones P
                                    JOIN usuarios U
                                        ON U.id = P.id_usuario
                                    LEFT JOIN usuarios_habitos UH
                                        ON UH.id = P.id_usuario_habito
                                    LEFT JOIN insignias IA
                                        ON IA.num_dias = (
                                            SELECT MAX(i1.num_dias)
                                            FROM insignias i1
                                            WHERE i1.num_dias <= UH.dias_completados
                                        )
                                    LEFT JOIN me_gusta_publicaciones LP
                                        ON LP.id_publicacion = P.id
                                        AND LP.id_usuario = %s
                                    WHERE {where_sql}
                                    ORDER BY P.fecha_creacion DESC
                                    LIMIT %s OFFSET %s
                                    """
        params = [userId] + params_where + [limit, offset]
        cursor.execute(consultar_publicaciones, tuple(params))
        publicaciones = cursor.fetchall()

        return {
            "publicaciones": [
                {
                    "id": f[0],
                    "idUsuario": f[1],
                    "username": f[2],
                    "imagenUsuario": f[3],
                    "nombreHabito": f[4],
                    "imagenNivel": f[5],
                    "contenido": f[6],
                    "imagenPublicacion": f[7],
                    "meGusta": f[8],
                    "comentarios": f[9],
                    "ox": f[10],
                    "oy": f[11],
                    "tipo": f[12],
                    "fechaCreacion": f[13],
                    "likedByMe": f[14],
                }
                for f in publicaciones
            ],
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        cursor.close()
        conn.close()

def like_user_service(id_publicacion:int, idUser:int):
    conn = obtener_conexion()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT id FROM me_gusta_publicaciones WHERE id_publicacion = %s AND id_usuario = %s",(id_publicacion, idUser))
        resultado = cursor.fetchone()
        cursor.execute("SELECT id_usuario FROM publicaciones WHERE id = %s", (id_publicacion,))
        id_usuario_destino = cursor.fetchone()
        if not id_usuario_destino:
            raise HTTPException(status_code=404, detail='Usuario no encontrado en las publicaciones')
        if resultado:
            
            cursor.execute("DELETE FROM me_gusta_publicaciones WHERE id = %s", (resultado[0],))
            cursor.execute("DELETE FROM notificaciones WHERE id_publicacion = %s AND id_usuario_destino = %s AND id_usuario_origen = %s", (id_publicacion, id_usuario_destino[0], idUser))
            cursor.execute("UPDATE publicaciones SET me_gusta = GREATEST(me_gusta - 1, 0) WHERE id = %s", (id_publicacion,))
            liked=False
        else:
            cursor.execute("""
                            INSERT INTO me_gusta_publicaciones(id_publicacion, id_usuario)
                            VALUES(%s, %s)
                        """,(id_publicacion, idUser))
            cursor.execute("UPDATE publicaciones SET me_gusta = me_gusta + 1 WHERE id = %s", (id_publicacion,))
            cursor.execute("INSERT INTO notificaciones (id_usuario_destino, id_usuario_origen, id_publicacion, tipo) VALUES(%s, %s, %s, %s)", (id_usuario_destino[0], idUser, id_publicacion, 'like'))
            liked=True
            
        conn.commit()
        return{"liked": liked}
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        cursor.close()
        conn.close()

def obtener_imagen_publicacion_servicio(filename:str, userId):
    conn = obtener_conexion()
    cursor = conn.cursor()
    
    BASE_DIR = Path(__file__).resolve().parents[3]
    UPLOAD_DIR = BASE_DIR / "uploads_private"
    try:
        cursor.execute("""
            SELECT P.id_usuario
            FROM publicaciones P
            WHERE P.url_imagen = %s
        """, (filename,))

        publicacion = cursor.fetchone()

        if publicacion is None:
            raise HTTPException(status_code=404, detail="Imagen no encontrada")

        id_dueño = publicacion[0]

        puede_ver = id_dueño == userId

        if not puede_ver:
            cursor.execute("""
                SELECT 1
                FROM seguidores
                WHERE id_usuario = %s
                AND id_seguidor = %s
            """, (id_dueño, userId))

            puede_ver = cursor.fetchone() is not None

        if not puede_ver:
            raise HTTPException(status_code=403, detail="No tienes permiso para ver esta imagen")

        ruta = UPLOAD_DIR / filename

        if not ruta.exists():
            raise HTTPException(status_code=404, detail="Archivo no encontrado")

        return FileResponse(ruta)

    finally:
        cursor.close()
        conn.close()
def obtener_comentarios_service(idUser:int, idPublicacion:int, limit:int, offset:int):
    conn = obtener_conexion()
    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            SELECT
                C.id,
                C.id_publicacion,
                C.contenido,
                C.fecha_creacion,
                U.username,
                U.url_imagen
            FROM comentarios C
            JOIN usuarios U
                ON U.id = C.id_usuario
            WHERE C.id_publicacion = %s
            ORDER BY C.fecha_creacion DESC
            LIMIT %s OFFSET %s
        """, (idPublicacion, limit, offset))

        comentarios = cursor.fetchall()

        return {
            "comentarios": [
                {
                    "id": c[0],
                    "idPublicacion": c[1],
                    "contenido": c[2],
                    "fechaCreacion": c[3],
                    "username": c[4],
                    "imagenUsuario": c[5],
                }
                for c in comentarios
            ],
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        cursor.close()
        conn.close()

def publicar_comentario_servicio(idPublicacion:int, comentario:str, idUser:int):
    conn = obtener_conexion()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT id FROM publicaciones WHERE id = %s", (idPublicacion,))
        resultado = cursor.fetchone()
        if not resultado:
            raise HTTPException(
                status_code=404,
                detail='Publicacion no encontrada'
            )
        cursor.execute("SELECT id_usuario FROM publicaciones WHERE id = %s", (idPublicacion,))
        id_usuario_destino = cursor.fetchone()
        if not id_usuario_destino:
            raise HTTPException(status_code=404, detail='Usuario no encontrado en las publicaciones')
        
        cursor.execute("""
                        INSERT INTO comentarios (id_publicacion, id_usuario, contenido)
                        VALUES(%s,%s,%s)
                        RETURNING id
                       """, (idPublicacion, idUser, comentario))
        id_comentario = cursor.fetchone()
        cursor.execute("INSERT INTO notificaciones (id_usuario_destino, id_usuario_origen, id_comentario, tipo) VALUES(%s, %s, %s, %s)", (id_usuario_destino[0], idUser, id_comentario[0],'comment'))
        cursor.execute("""
                        UPDATE publicaciones
                        SET comentarios = comentarios + 1
                        WHERE id = %s
                       """, (idPublicacion,))
        conn.commit()
        
    except HTTPException:
        conn.rollback()
        raise
    
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=500,detail=str(e))
    
    finally:
        cursor.close()
        conn.close()

def editar_habito_servicio(id_habito: int, data, userId: int):
    conn = obtener_conexion()
    cursor = conn.cursor()

    try:
        cursor.execute("""
            UPDATE usuarios_habitos
            SET frecuencia = %s,
                objetivo = %s,
                tiempo = %s,
                notificaciones = %s,
                duracion_restante = %s,
                estado = 'pendiente'
            WHERE id = %s
            AND id_usuario = %s
        """, (data.frecuencia, data.objetivo, data.tiempo, data.notificaciones, data.tiempo, id_habito, userId))

        if cursor.rowcount == 0:
            raise HTTPException(status_code=404, detail="Hábito no encontrado")

        conn.commit()

    except HTTPException:
        conn.rollback()
        raise

    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=500, detail=str(e))

    finally:
        cursor.close()
        conn.close()