import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from .database import engine, Base, SessionLocal
from .models import Usuario
from .auth import get_password_hash
from .routers import auth, products, movements, dashboard, categories, suppliers

Base.metadata.create_all(bind=engine)

def sembrar_admin():
    db = SessionLocal()
    try:
        admin = db.query(Usuario).filter(Usuario.nombre_usuario == "admin").first()
        if not admin:
            admin = Usuario(
                nombre_usuario="admin",
                nombre_completo="Ing. Carlos Zorrilla",
                correo="carlos.zorrilla@mineraloscaballos.com",
                contrasena_hash=get_password_hash("admin123"),
                rol="admin",
                activo=True
            )
            db.add(admin)
            db.commit()
            print("Usuario administrador creado: admin / admin123")
    finally:
        db.close()

sembrar_admin()

app = FastAPI(
    title="Sistema de Inventario - Minera Los Caballos",
    description="API REST para control de inventario, costeo PMP, proveedores y vales de almacén",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(categories.router)
app.include_router(suppliers.router)
app.include_router(products.router)
app.include_router(movements.router)
app.include_router(dashboard.router)

app_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
frontend_dir = os.path.join(app_root, "frontend")

if os.path.exists(frontend_dir):
    app.mount("/static", StaticFiles(directory=frontend_dir), name="static")
    @app.get("/")
    def serve_frontend():
        return FileResponse(os.path.join(frontend_dir, "index.html"))

@app.get("/api/health")
def health_check():
    return {"status": "ok", "app": "Minera Los Caballos Inventory API", "version": "1.0.0"}
