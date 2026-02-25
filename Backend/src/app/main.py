from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware

# from app.auth.refresh import router as refresh
# from app.auth.login import router as login
# from app.auth.registro import router as register
from app.usuarios.router import router as usuarios
from app.auth.router import router as auth_router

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

# app.include_router(login)
# app.include_router(register)
# app.include_router(refresh)
# app.include_router(habitosPredefinidos)
# app.include_router(habitosUsuarios)
app.include_router(auth_router)
app.include_router(usuarios)

@app.get("/auth/refresh/debug")
def debug_cookies(request: Request):
    print("Cookies recibidas:", request.cookies)
    # return {"cookies": dict(request.cookies)}