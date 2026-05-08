from fastapi import FastAPI, Request
from pathlib import Path
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager
from app.core.jobcron import start_scheduler, stop_scheduler

from app.usuarios.router import router as usuarios
from app.auth.router import router as auth_router
from app.mail.email_router import email_router as email

BASE_DIR = Path(__file__).resolve().parents[2]
UPLOAD_DIR = BASE_DIR / "uploads_public"

@asynccontextmanager
async def lifespan(app: FastAPI):
    start_scheduler()
    yield
    stop_scheduler()

app = FastAPI(lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:4200",  #app Angular en desarrollo
        "http://127.0.0.1:4200",  #por si usa esa dirección
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)    

app.include_router(auth_router)
app.include_router(usuarios)
app.include_router(email)  

app.mount("/uploads", StaticFiles(directory=UPLOAD_DIR), name="uploads")

@app.get("/auth/refresh/debug")
def debug_cookies(request: Request):
    print("Cookies recibidas:", request.cookies)
    # return {"cookies": dict(request.cookies)}