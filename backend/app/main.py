import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from .database import engine, Base, SessionLocal
from .models import Usuario
from .auth import get_password_hash
from .routers import auth, products, entries, exits, dashboard, categories, suppliers, units, personnel, cost_centers

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Sistema de Inventario - Minera Los Caballos",
    description="API REST de Gestión de Almacén, Kardex, Costeo PMP y Vales de Entrega",
    version="2.0.0"
)

origins = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
    "https://minera-los-caballos-inventario.vercel.app",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_origin_regex=r"https://.*\.vercel\.app",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(units.router)
app.include_router(categories.router)
app.include_router(suppliers.router)
app.include_router(cost_centers.router)
app.include_router(personnel.router)
app.include_router(products.router)
app.include_router(entries.router)
app.include_router(exits.router)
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
    return {"status": "ok", "app": "Minera Los Caballos Inventory API", "version": "2.0.0"}
