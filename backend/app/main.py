import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from .database import engine, Base, SessionLocal
from .models import User
from .auth import get_password_hash
from .routers import auth, products, movements, dashboard

Base.metadata.create_all(bind=engine)

def seed_admin():
    db = SessionLocal()
    try:
        admin = db.query(User).filter(User.username == "admin").first()
        if not admin:
            admin = User(
                username="admin",
                full_name="Ing. Carlos Zorrilla",
                email="admin@mineraloscaballos.com",
                hashed_password=get_password_hash("admin123"),
                role="admin",
                is_active=True
            )
            db.add(admin)
            db.commit()
            print("Admin user seeded: admin / admin123")
    finally:
        db.close()

seed_admin()

app = FastAPI(
    title="Sistema de Inventario - Minera Los Caballos",
    description="API REST para control de inventario, costeo PMP y vales de almacén",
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
