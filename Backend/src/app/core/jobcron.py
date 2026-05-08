from datetime import datetime

from apscheduler.schedulers.background import BackgroundScheduler
from app.core.conexion import obtener_conexion
from app.mail.email_router import send_email
import asyncio

scheduler = BackgroundScheduler(timezone="Europe/Madrid")

def revisarHabitosNoCompletados():
    # Aquí puedes implementar la lógica para revisar los hábitos no completados y enviar notificaciones a los usuarios.
    try:
        conexion = obtener_conexion()
        cursor = conexion.cursor()
        cursor.execute("""
                    SELECT
                        email,
                        username,
                        ARRAY_AGG(nombre_habito ORDER BY dias_completados DESC) AS habitos_pendientes
                    FROM (
                        SELECT
                            U.mail AS email,
                            U.username AS username,
                            UH.habito AS nombre_habito,
                            UH.dias_completados,
                            ROW_NUMBER() OVER (
                                PARTITION BY U.id
                                ORDER BY UH.dias_completados DESC
                            ) AS rn
                        FROM usuarios_habitos UH
                        JOIN usuarios U
                            ON UH.id_usuario = U.id
                        WHERE UH.notificaciones = true
                        AND UH.estado != 'completado'
                        AND (
                            UH.ultima_fecha_completado < CURRENT_DATE
                            OR UH.ultima_fecha_completado IS NULL
                        )
                    ) ranked
                    WHERE rn <= 5
                    GROUP BY email, username;
                    """)
        resultados = cursor.fetchall()
        usuarios = [
            {
                "email": row[0],
                "username": row[1],
                "habitos_pendientes": row[2]
            } 
            for row in resultados
        ]
        print(usuarios)
        if usuarios:
            asyncio.run(enviar_notificaciones(usuarios))
            
    except Exception as e:
        print(f"Error al revisar hábitos no completados: {e}")
    finally:
        cursor.close()
        conexion.close()
        
def resetHabitos():
    try:
        conexion = obtener_conexion()
        cursor = conexion.cursor()
        cursor.execute("""
                    UPDATE usuarios_habitos
                    SET estado = 'pendiente', duracion_restante = duracion_total
                    WHERE estado = 'completado'
                    """)
        conexion.commit()
    except Exception as e:
        print(f"Error al resetear hábitos: {e}")
    finally:
        cursor.close()
        conexion.close()

def start_scheduler():
    if not scheduler.running:
        scheduler.add_job(
            revisarHabitosNoCompletados, 
            "cron",
            hour=20,
            minute=12,
            id="habitos_no_completados_diario",
            replace_existing=True,
        )
        scheduler.add_job(
            resetHabitos, 
            "cron",
            hour=0,
            minute=0,
            id="habitos_reseteados_diario",
            replace_existing=True,
        )
        scheduler.start()

def stop_scheduler():
    if scheduler.running:
        scheduler.shutdown()
        
async def enviar_notificaciones(usuarios):
    tasks = []
    
    for usuario in usuarios:
        tasks.append(
            send_email(
                to=usuario['email'],
                subject=f"Recordatorio de hábitos pendientes para {usuario['username']}",
                user_name=usuario['username'],
                habitos_pendientes=usuario['habitos_pendientes']
            )
        )
        
    await asyncio.gather(*tasks)