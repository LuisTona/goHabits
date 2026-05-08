import os
from fastapi_mail import FastMail, MessageSchema, ConnectionConfig, MessageType
from email_validator import validate_email, EmailNotValidError
from dotenv import load_dotenv
from jinja2 import Environment, FileSystemLoader
from pathlib import Path

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent
TEMPLATE_DIR = BASE_DIR / "template"

class EmailManager:
    conf = ConnectionConfig(
        MAIL_USERNAME=os.getenv("MAIL_USERNAME"),
        MAIL_PASSWORD=os.getenv("MAIL_PASSWORD"),
        MAIL_FROM=os.getenv("MAIL_FROM"),
        MAIL_PORT=int(os.getenv("MAIL_PORT")),
        MAIL_SERVER=os.getenv("MAIL_SERVER"),
        MAIL_STARTTLS=True,
        MAIL_SSL_TLS=False,
        VALIDATE_CERTS = True
    )
    async def send_email(self, to: str, subject: str, user_name: str = None, habitos_pendientes: str = None):
        try:
            # Validar la dirección de correo electrónico
            valid = validate_email(to)
            to = valid.email
            
            env = Environment(loader=FileSystemLoader(str(TEMPLATE_DIR))) 
            template = env.get_template("notificacion_habito.html")
            
            html_content = template.render(user_name=user_name, habitos_pendientes=habitos_pendientes)
            
            logo_path = BASE_DIR.parents[2] / "uploads_public" / "logoNegro.png"
            if not logo_path.exists():
                raise ValueError(f"El archivo de logo no se encuentra en la ruta: {logo_path}")
            
            adjunto = {
                "file": str(logo_path),
                "filename": "logoNegro.png",
                "type": "image/png",
                "headers": {"Content-ID": "<logo_image>"}
            }
            
            message = MessageSchema(
                subject=subject,
                recipients=[to],
                body=html_content,
                subtype=MessageType.html,
                attachments=[adjunto]
            )
            
            fm = FastMail(self.conf)
            await fm.send_message(message)
            
        except EmailNotValidError as e:
            raise ValueError(f"Dirección de correo no válida: {str(e)}")
        except Exception as e:
            raise ValueError(f"Error al enviar el correo electrónico: {str(e)}")
