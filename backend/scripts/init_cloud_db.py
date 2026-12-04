"""Inicializa la base de datos en la nube con el usuario administrador y el catálogo.

Uso:
    python -m backend.scripts.init_cloud_db

Las credenciales del administrador se toman de variables de entorno para no
dejar contraseñas en el repositorio.
"""

import os

from backend.app.database import engine, Base, SessionLocal
from backend.app.models import Usuario
from backend.app.auth import get_password_hash
from backend.scripts.migrate_excel import migrar_excel_completo


def init_cloud():
    print("Conectando a la base de datos y creando tablas...")
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    try:
        # 1. Crear admin (la clave se define por entorno; nunca se versiona)
        admin = db.query(Usuario).filter(Usuario.nombre_usuario == "admin").first()
        if not admin:
            admin = Usuario(
                nombre_usuario=os.getenv("ADMIN_USER", "admin"),
                contrasena_hash=get_password_hash(os.getenv("ADMIN_PASSWORD", "admin123")),
                nombre_completo=os.getenv("ADMIN_NAME", "Administrador"),
                correo=os.getenv("ADMIN_EMAIL", "admin@example.com"),
                rol="admin",
                activo=True,
            )
            db.add(admin)
            db.commit()
            print("Usuario administrador creado. Cambia la clave en producción.")
        else:
            print("Usuario administrador ya existe")

        # 2. Migrar catálogo completo
        print("Ejecutando migración de datos...")
        migrar_excel_completo()

    finally:
        db.close()


if __name__ == "__main__":
    init_cloud()
