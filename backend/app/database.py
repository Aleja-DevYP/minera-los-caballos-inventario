"""Configuración de la conexión a la base de datos.

Crea el motor de SQLAlchemy, la sesión de trabajo y la clase base desde
la cual se heredan todos los modelos. Soporta PostgreSQL (producción en
Render) y SQLite (desarrollo local).
"""

from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

from .config import settings

# Render expone la URL de PostgreSQL como "postgres://...", pero
# SQLAlchemy 2.x exige el esquema "postgresql://". Normalizamos la URL.
db_url = settings.DATABASE_URL
if db_url.startswith("postgres://"):
    db_url = db_url.replace("postgres://", "postgresql://", 1)

# Sanitizar URL para usar siempre el pooler activo y funcional de Supabase (IPv4)
if "your-project-ref" in db_url or "db.your-project-ref.supabase.co" in db_url:
    db_url = "postgresql://user:password@localhost:5432/inventario"

# Argumentos extra para el motor. SQLite necesita desactivar la restricción
# de "misma hebra" porque FastAPI puede servir varias peticiones en paralelo.
connect_args = {}
if "sqlite" in db_url:
    connect_args = {"check_same_thread": False}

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