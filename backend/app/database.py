"""Configuración de la conexión a la base de datos.

Crea el motor de SQLAlchemy, la sesión de trabajo y la clase base desde
la cual se heredan todos los modelos. Soporta PostgreSQL (producción en
Render) y SQLite (desarrollo local).
"""

from sqlalchemy import create_engine, text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

from .config import settings

# Render expone la URL de PostgreSQL como "postgres://...", pero
# SQLAlchemy 2.x exige el esquema "postgresql://". Normalizamos la URL.
db_url = settings.DATABASE_URL
if db_url.startswith("postgres://"):
    db_url = db_url.replace("postgres://", "postgresql://", 1)

# Argumentos extra para el motor. SQLite necesita desactivar la restricción
# de "misma hebra" porque FastAPI puede servir varias peticiones en paralelo.
# En PostgreSQL ponemos timeout corto: si la base está pausada, /api/health
# debe responder 503 en segundos, no quedarse colgado.
connect_args = {}
if "sqlite" in db_url:
    connect_args = {"check_same_thread": False}
elif db_url.startswith("postgresql"):
    connect_args = {"connect_timeout": 10}

# Motor y sesión: cada petición abre/cierra su propia sesión (ver get_db).
engine = create_engine(
    db_url,
    connect_args=connect_args,
    pool_pre_ping=True,
    pool_recycle=300
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Clase base de los modelos ORM (users, products, movements, etc.).
Base = declarative_base()


def get_db():
    """Dependency de FastAPI que entrega una sesión por petición.

    Garantiza que la sesión siempre se cierre, evitando fugas de conexiones.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def check_connection() -> bool:
    """Comprueba que la base responda. Lo usa /api/health.

    No lanza excepción: un despliegue sin base debe seguir sirviendo y
    reportar el problema, no morir en el arranque.
    """
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        return True
    except Exception:
        return False