import asyncio
import logging
import os
import threading
import time
from contextlib import asynccontextmanager

from fastapi import FastAPI, Response, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from .database import engine, Base, SessionLocal, check_connection
from .models import Usuario
from .auth import get_password_hash
from .routers import auth, products, entries, exits, dashboard, categories, suppliers, units, personnel, cost_centers

logger = logging.getLogger("uvicorn.error")

# Reintentos para crear el esquema. Si Supabase está pausado al arrancar,
# create_all lanzaba excepción durante el import y Render entraba en crash
# loop (diciembre 2026). Ahora la API abre el puerto igual y reintenta aparte.
SCHEMA_ATTEMPTS = 12
SCHEMA_FIRST_DELAY = 5
SCHEMA_MAX_DELAY = 60
# Cuánto espera el arranque a que el esquema esté listo antes de servir igual.
# Si la base está lenta, la API no se cae: sigue reintentando en segundo plano.
SCHEMA_STARTUP_WAIT = 30


def init_schema() -> None:
    """Crea las tablas que falten sin tumbar el arranque si la base no responde."""
    for attempt in range(1, SCHEMA_ATTEMPTS + 1):
        try:
            Base.metadata.create_all(bind=engine)
            logger.info("Esquema verificado contra la base (intento %s)", attempt)
            return
        except Exception as exc:
            delay = min(SCHEMA_FIRST_DELAY * attempt, SCHEMA_MAX_DELAY)
            logger.warning(
                "Base de datos no disponible (intento %s/%s): %s. Reintento en %ss",
                attempt,
                SCHEMA_ATTEMPTS,
                exc,
                delay,
            )
            if attempt == SCHEMA_ATTEMPTS:
                logger.error(
                    "Se agotaron los reintentos de esquema. La API sigue en pie en modo "
                    "degradado y /api/health responderá 503 hasta que la base vuelva."
                )
                return
            time.sleep(delay)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # En un hilo aparte para que el puerto quede abierto de inmediato: Render
    # considera sano el servicio en cuanto escucha, no cuando la base responde.
    schema_thread = threading.Thread(target=init_schema, name="init-schema", daemon=True)
    schema_thread.start()

    # Espera acotada para que, con la base sana, las tablas existan antes del
    # primer request (create_all ya no bloquea el import).
    await asyncio.to_thread(schema_thread.join, SCHEMA_STARTUP_WAIT)
    if schema_thread.is_alive():
        logger.warning(
            "La base no respondió en %ss; la API arranca igual y sigue reintentando.",
            SCHEMA_STARTUP_WAIT,
        )

    yield


app = FastAPI(
    title="Sistema de Inventario - Minera Los Caballos",
    description="API REST de Gestión de Almacén, Kardex, Costeo PMP y Vales de Entrega",
    version="2.0.0",
    lifespan=lifespan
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
def health_check(response: Response):
    db_ok = check_connection()
    if not db_ok:
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    return {
        "status": "ok" if db_ok else "degraded",
        "database": db_ok,
        "app": "Minera Los Caballos Inventory API",
        "version": "2.0.0",
    }
