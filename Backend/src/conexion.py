import psycopg2

def obtener_conexion():
    try:
        conexion = psycopg2.connect(
            dbname="gohabits_db",
            user="gohabits_user",
            password="project-angular",
            host="192.168.56.240",
            port="5432"
        )
        print("Conexión exitosa a la base de datos.")
        return conexion
    except psycopg2.Error as e:
        print(f"Error al conectar a la base de datos: {e}")
        return None