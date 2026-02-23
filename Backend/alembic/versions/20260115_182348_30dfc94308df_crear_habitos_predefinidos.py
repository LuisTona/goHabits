"""crear habitos predefinidos

Revision ID: 30dfc94308df
Revises: 7d6243d829d8
Create Date: 2026-01-15 18:14:40.801686

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '30dfc94308df'
down_revision: Union[str, Sequence[str], None] = '7d6243d829d8'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        'habitos_predefinidos',
        sa.Column('id', sa.Integer, primary_key=True),
        sa.Column('habito', sa.String(length=100), nullable=False, unique=True),
    )

    # Insertar datos iniciales
    op.execute("""
        INSERT INTO habitos_predefinidos (habito) VALUES
        
        ('Andar en bicicleta'),
        ('Aprender diseño o edición digital'),
        ('Dibujar o pintar'),
        ('Dormir siesta breve'),
        ('Escribir (novela, diario, blog)'),
        ('Escuchar audiolibros'),
        ('Estudiar para exámenes'),
        ('Estudiar un nuevo idioma'),
        ('Hablar con familia o amigos'),
        ('Hacer un curso online'),
        ('Jugar o hacer una actividad recreativa'),
        ('Leer libros'),
        ('Limpiar o ordenar espacios'),
        ('Meditar'),
        ('Organizar archivos o notas'),
        ('Pasear al aire libre'),
        ('Preparar comida saludable'),
        ('Trabajar sin distracciones (pomodoro)'),
        ('Yoga o estiramientos'),
        ('Hacer ejercicio'),
        ('Practicar un instrumento musical'),
        ('Hacer jardinería'),
        ('Tomar fotografías'),
        ('Realizar manualidades o bricolaje'),
        ('Participar en voluntariado'),
        ('Planificar la semana o el día siguiente'),
        ('Desconectar de dispositivos electrónicos'),
        ('Hacer ejercicios de respiración profunda'),
        ('Visitar museos o exposiciones');
        """)


def downgrade() -> None:
    op.drop_table('habitos_predefinidos')
