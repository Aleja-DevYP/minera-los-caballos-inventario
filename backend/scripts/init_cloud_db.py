from backend.app.database import engine, Base, SessionLocal
from backend.app.models import Usuario, UnidadMedida, Categoria, CentroCosto, PersonalAutorizado
from backend.app.auth import get_password_hash
from backend.scripts.migrate_excel import migrar_excel_completo

def init_cloud():
    print("Conectando a la base de datos y creando tablas...")
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    
    try:
        # 1. Crear Admin
        admin = db.query(Usuario).filter(Usuario.nombre_usuario == "admin").first()
        if not admin:
            admin = Usuario(
                nombre_usuario="admin",
                contrasena_hash=get_password_hash("admin123"),
                nombre_completo="Ing. Carlos Zorrilla",
                correo="carlos.zorrilla@mineraloscaballos.com",
                rol="admin",
                activo=True
            )
            db.add(admin)
            db.commit()
            print("Usuario administrador creado: admin / admin123")
        else:
            print("Usuario administrador ya existe")
            
        # 2. Migrar catálogo completo
        print("Ejecutando migración de datos...")
        migrar_excel_completo()
            
    finally:
        db.close()

if __name__ == "__main__":
    init_cloud()
