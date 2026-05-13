from sqlalchemy import Column, Integer, String, DateTime, UniqueConstraint, func, Boolean, ForeignKey as FK, Date, Time
from sqlalchemy.orm import relationship
from datetime import datetime
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy import Index

Base = declarative_base()

class usuarios(Base):
    __tablename__ = 'usuarios'

    id = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(String(50), unique=True, nullable=False)
    surname = Column(String(50), nullable=True)
    nacimiento = Column(Date, nullable=True)
    password = Column(String(255), nullable=False)
    mail = Column(String(100), unique=True, nullable=False)
    telefono = Column(String(20), nullable=True)
    direccion = Column(String(255), nullable=True)
    url_imagen = Column(String(255), nullable=True)
    privacy = Column(Boolean, nullable=False, default=False)
    fecha_creacion = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

class sesiones(Base):
    __tablename__ = 'sesiones'

    id = Column(Integer, primary_key=True, autoincrement=True)
    id_usuario = Column(Integer, FK("usuarios.id"), nullable=False)
    token = Column(String(255), unique=True, nullable=False)
    fecha_creacion = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    fecha_expiracion = Column(DateTime(timezone=True), nullable=False)

class usuarios_habitos(Base):
    __tablename__ = 'usuarios_habitos'

    id = Column(Integer, primary_key=True, autoincrement=True)
    id_usuario = Column(Integer, FK("usuarios.id"), nullable=False)
    habito = Column(String(100), nullable=False)
    fecha_creacion = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    
    personalizado = Column(Boolean, nullable=False, default=False)
    notificaciones = Column(Boolean, nullable=False, default=True)
    
    dias_completados = Column(Integer, nullable=True, default=0)
    frecuencia = Column(String(50), nullable=False)
    objetivo = Column(Integer, nullable=False)
    
    tiempo = Column(Integer, nullable=False)  # duración en segundos
    duracion_restante = Column(Integer, nullable=True)  # duración restante en segundos
    
    estado = Column(String(20), nullable=False, default='pendiente')  # pendiente, en progreso, completado
    inicio_habito = Column(DateTime(timezone=True), nullable=True)  # fecha y hora de inicio del hábito
    
    ultima_fecha_completado = Column(DateTime(timezone=True), nullable=True)  # fecha y hora de la última vez que se completó el hábito

    registros = relationship("registros_habitos", back_populates="usuario_habito")

class registros_habitos(Base):
    __tablename__ = 'registros_habitos'

    id = Column(Integer, primary_key=True, autoincrement=True)
    id_usuario_habito = Column(Integer, FK("usuarios_habitos.id"), nullable=False)
    
    semana_inicio = Column(Date, nullable=False, server_default=func.current_date())
    veces_completado = Column(Integer, nullable=False, default=0)
    completado = Column(Boolean, nullable=False, default=False)
    
    usuario_habito = relationship("usuarios_habitos", back_populates="registros")
    __table_args__ = (
        UniqueConstraint(
            "id_usuario_habito",
            "semana_inicio",
            name="uq_registro_habito_semana"
        ),
    )
class publicaciones(Base):
    __tablename__ = 'publicaciones'

    id = Column(Integer, primary_key=True, autoincrement=True)
    id_usuario = Column(Integer, FK("usuarios.id"), nullable=False)
    id_usuario_habito = Column(Integer, FK("usuarios_habitos.id", ondelete="SET NULL"), nullable=True)

    tipo = Column(String(30), nullable=False)
    contenido = Column(String(500), nullable=False)
    url_imagen = Column(String(255), nullable=True)
    
    me_gusta = Column(Integer, nullable=False, default=0)
    comentarios = Column(Integer, nullable=False, default=0)
    
    ox = Column(Integer, nullable=False, default=0)  # número de las coordenadas ox en % de las publicaciones del usuario
    oy = Column(Integer, nullable=False, default=0)  # numero de las coordenadas oy en % de las publicaciones del usuario
    
    fecha_creacion = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

class me_gusta_publicaciones(Base):
    __tablename__ = 'me_gusta_publicaciones'

    id = Column(Integer, primary_key=True, autoincrement=True)
    id_publicacion = Column(Integer, FK("publicaciones.id"), nullable=False)
    id_usuario = Column(Integer, FK("usuarios.id"), nullable=False)
    fecha_creacion = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    __table_args__=(
        UniqueConstraint("id_publicacion", "id_usuario", name="uq_like_usuario_publicacion"),
    )
    
class comentarios(Base):
    __tablename__ = 'comentarios'

    id = Column(Integer, primary_key=True, autoincrement=True)
    id_publicacion = Column(Integer, FK("publicaciones.id"), nullable=False)
    id_usuario = Column(Integer, FK("usuarios.id"), nullable=False)
    contenido = Column(String(500), nullable=False)
    fecha_creacion = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

class seguidores(Base):
    __tablename__ = 'seguidores'

    id = Column(Integer, primary_key=True, autoincrement=True)
    id_usuario = Column(Integer, FK("usuarios.id"), nullable=False)
    id_seguidor = Column(Integer, FK("usuarios.id"), nullable=False)
    fecha_creacion = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    __table_args__=(
        UniqueConstraint("id_usuario", "id_seguidor", name="uq_usuario_seguidor"),
    )

class grupos(Base):
    __tablename__ = 'grupos'

    id = Column(Integer, primary_key=True, autoincrement=True)
    nombre = Column(String(100), unique=True, nullable=False)
    descripcion = Column(String(300), nullable=True)
    fecha_creacion = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    privacy = Column(Boolean, nullable=False, default=True)  # True = privado, False = público
    imagen_url = Column(String(255), nullable=True)

class usuarios_grupos(Base):
    __tablename__ = 'usuarios_grupos'

    id = Column(Integer, primary_key=True, autoincrement=True)
    id_usuario = Column(Integer, FK("usuarios.id"), nullable=False)
    id_grupo = Column(Integer, FK("grupos.id"), nullable=False)
    fecha_creacion = Column(DateTime(timezone=True), server_default=func.now(), nullable=False) # fecha de unión al grupo
    rol = Column(String(50), nullable=False, default='miembro')  # rol predeterminado
    
class habitos_grupos(Base):
    __tablename__ = 'habitos_grupos'

    id = Column(Integer, primary_key=True, autoincrement=True)
    id_grupo = Column(Integer, FK("grupos.id"), nullable=False)
    habito = Column(String(100), nullable=False)
    fecha_creacion = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    
class habitos_usuarios_grupos(Base):
    __tablename__ = 'habitos_usuarios_grupos'

    id = Column(Integer, primary_key=True, autoincrement=True)
    id_usuario = Column(Integer, FK("usuarios.id"), nullable=False)
    id_habito_grupo = Column(Integer, FK("habitos_grupos.id"), nullable=False) #id del hábito del grupo
    fecha_creacion = Column(DateTime(timezone=True), server_default=func.now(), nullable=False) # fecha en la que se añade el hábito al usuario
    frecuencia_semanal = Column(String(50), nullable=False, default='semanal')
    numero_veces_hacer = Column(Integer, nullable=False, default=0)
    dias_completados = Column(Integer, nullable=False, default=0)
    completado_hoy = Column(Boolean, nullable=False, default=False)
    
    registros = relationship("registros_habitos_grupos", back_populates="habito_usuario_grupo")

class registros_habitos_grupos(Base):
    __tablename__ = 'registros_habitos_grupos'

    id = Column(Integer, primary_key=True, autoincrement=True)
    id_habito_usuario_grupo = Column(Integer, FK("habitos_usuarios_grupos.id"), nullable=False)
    
    semana_inicio = Column(Date, nullable=False, server_default=func.current_date())
    veces_completado = Column(Integer, nullable=False, default=0)
    completado = Column(Boolean, nullable=False, default=False)
    
    hora_inicio = Column(Time, nullable=True) # hora en que se realiza el hábito
    duracion_habito = Column(Integer, nullable=True)  # es la duración en minutos
    
    habito_usuario_grupo = relationship("habitos_usuarios_grupos", back_populates="registros")

class insignias(Base):
    __tablename__ = 'insignias'

    id = Column(Integer, primary_key=True, autoincrement=True)
    num_dias = Column(Integer, nullable=False) # número de días para obtener la insignia
    imagen_url = Column(String(255), nullable=True)

class usuarios_insignias(Base):
    __tablename__ = 'usuarios_insignias'

    id = Column(Integer, primary_key=True, autoincrement=True)
    id_usuario = Column(Integer, FK("usuarios.id"), nullable=False)
    id_insignia = Column(Integer, FK("insignias.id"), nullable=False)
    fecha_obtencion = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

class habitos_predefinidos(Base):
    __tablename__ = 'habitos_predefinidos'

    id = Column(Integer, primary_key=True, autoincrement=True)
    habito = Column(String(100), nullable=False, unique=True)

from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Text
from sqlalchemy.sql import func

class notificacion(Base):
    __tablename__ = "notificaciones"

    id = Column(Integer, primary_key=True, autoincrement=True)

    id_usuario_destino = Column(Integer, ForeignKey("usuarios.id"), nullable=False)
    id_usuario_origen = Column(Integer, ForeignKey("usuarios.id"), nullable=False)

    tipo = Column(String(30), nullable=False)
    # follow_request, like, comment

    id_publicacion = Column(Integer, ForeignKey("publicaciones.id"), nullable=True)
    id_comentario = Column(Integer, ForeignKey("comentarios.id"), nullable=True)
    id_solicitud_seguimiento = Column(Integer, nullable=True)

    fecha_creacion = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    __table_args__ = (
        Index("ix_notificaciones_destino_fecha", "id_usuario_destino", "fecha_creacion"),
    )
# POSIBLES TABLAS FUTURAS
# class habitos_recomendados(Base):
#     __tablename__ = 'habitos_recomendados'

#     id = Column(Integer, primary_key=True, autoincrement=True)
#     habito = Column(String(100), nullable=False)
