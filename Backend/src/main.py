from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware

from src.auth.refresh import router as refresh
from src.auth.login import router as login
from src.auth.registro import router as register
from src.habitosPredefinidos import router as habitosPredefinidos
from src.habitosUsuarios import router as habitosUsuarios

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

app.include_router(login)
app.include_router(register)
app.include_router(habitosPredefinidos)
app.include_router(habitosUsuarios)
app.include_router(refresh)

@app.get("/auth/refresh/debug")
def debug_cookies(request: Request):
    print("Cookies recibidas:", request.cookies)
    # return {"cookies": dict(request.cookies)}