from fastapi import APIRouter
from app.mail.email import EmailManager

email_router = APIRouter(
    prefix="/email",
    tags=["email"]
)

@email_router.post("/send-email/")
async def send_email(to: str, subject: str, user_name: str, habitos_pendientes: list):
    email_manager = EmailManager()
    try:
        await email_manager.send_email(to, subject, user_name=user_name, habitos_pendientes=habitos_pendientes)
        return {"message": f"Correo enviado a {to} exitosamente."}
    except ValueError as e:
        return {"error": str(e)}
