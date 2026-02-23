import psycopg2
from src.utils.settings import Settings
settings = Settings()

def obtener_conexion():
    try:
        conexion = psycopg2.connect(
            dbname= settings.db_name,
            user= settings.db_user,
            password= settings.db_password,
            host= settings.db_host,
            port= settings.db_port
        )
        return conexion
    except psycopg2.Error as e:
        print(f"Error al conectar a la base de datos: {e}")
        return None