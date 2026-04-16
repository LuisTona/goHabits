from fastapi import FastAPI, Request
from pathlib import Path
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.usuarios.router import router as usuarios
from app.auth.router import router as auth_router

BASE_DIR = Path(__file__).resolve().parents[2]
UPLOAD_DIR = BASE_DIR / "uploads_public"

app = FastAPI()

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

app.mount("/uploads", StaticFiles(directory=UPLOAD_DIR), name="uploads")

@app.get("/auth/refresh/debug")
def debug_cookies(request: Request):
    print("Cookies recibidas:", request.cookies)
    # return {"cookies": dict(request.cookies)}