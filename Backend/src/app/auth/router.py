from fastapi import APIRouter, Depends, Request, Response
from app.auth.schemas import MessageResponse, TokenResponse, UsuarioLogin, UsuarioRegistro
from app.auth.security import get_current_user
from app.auth.service import loginUser, logout_user, refresh_token, registro_user

router = APIRouter(
    prefix="/auth",
    tags=["auth"]
)

# --------------------- LOGIN --------------------- #
@router.post("/login", response_model=TokenResponse)
def loginUserServicio(body: UsuarioLogin, response: Response):
    access_token, refreshed_token = loginUser(body.username, body.password)
    
    response.set_cookie(
            key="refreshed_token",
            value=refreshed_token,
            httponly=True,
            secure=False,
            samesite="lax",
            max_age=30*24*60*60,  # Son 30 días
            path="/auth/refresh"
        )
    return {"access_token": access_token, "token_type": "bearer"}
# --------------------- REGISTRO --------------------- #
@router.post("/registro", status_code=201, response_model=MessageResponse)
def registro(body: UsuarioRegistro):
    registro_user(body.username, body.password, body.email)
    return {"message":"Usuario creado con exito"}

# --------------------- REFRESH --------------------- #
@router.post("/refresh", response_model=TokenResponse)
def refresh(request: Request):
    access_token = refresh_token(request)
    return {"access_token": access_token, "token_type": "bearer"}

@router.post("/logout", response_model=MessageResponse)
def logout(response: Response, userId: int = Depends(get_current_user)):
    logout_user(response, userId)
    return {"message": "Sesión cerrada exitosamente"}