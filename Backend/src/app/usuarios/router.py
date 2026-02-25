from fastapi import APIRouter, Depends
from app.auth.security import get_current_user
from app.usuarios.schemas import HabitoUsuario
from app.usuarios.service import obtener_habitos_predefinidos, agregar_habito_usuario

router = APIRouter(
    prefix="/usuarios",
    tags=["usuarios"]
)

@router.get("/habitosPredefinidos")
def get_habitos():
    habitos = obtener_habitos_predefinidos()
    print("Hábito predefinido obtenido:", habitos)  # Agrega este print para verificar el resultado
    return {"habitos_predefinidos": habitos}

@router.post("/crearHabito")
def agregar_habito_usuario_servicio(habito: HabitoUsuario, userId: int = Depends(get_current_user)):
    agregar_habito_usuario(habito, userId)
    return {"mensaje": "Hábito agregado exitosamente"}