import os
import sys

# Add project root to sys.path
root_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, root_dir)

from backend.app.database import engine, Base, SessionLocal
from backend.app.models import Usuario, UnidadMedida, Categoria, CentroCosto, PersonalAutorizado
from backend.app.auth import get_password_hash
from backend.scripts.import_excel import import_catalog

def init_cloud():
    print("Conectando a la base de datos y creando tablas...")
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    
    try:
        # 1. Crear Admin
        admin = db.query(Usuario).filter(Usuario.username == "admin").first()
        if not admin:
            admin = Usuario(
                username="admin",
                password_hash=get_password_hash("admin123"),
                nombre_completo="Ing. Carlos Zorrilla",
                email="carlos.zorrilla@mineraloscaballos.com",
                rol="admin",
                activo=True
            )
            db.add(admin)
            db.commit()
            print("Usuario administrador creado: admin / admin123")
        else:
            print("Usuario administrador ya existe")
            
        # 2. Crear Centros de Costo iniciales si no existen
        ccs = [
            ("PLANTA CLEIBERT", "Planta Principal de Procesamiento"),
            ("JUMBO 325", "Frente de Perforación Mecanizada"),
            ("MINA SUBTERRÁNEA", "Nivel -50 Galería Central"),
            ("SERVICIOS GENERALES", "Mantenimiento, Taller y Campamento"),
            ("LABORATORIO QUÍMICO", "Análisis Metalúrgico y Ensayos")
        ]
        for nombre, desc in ccs:
            if not db.query(CentroCosto).filter(CentroCosto.nombre == nombre).first():
                db.add(CentroCosto(nombre=nombre, descripcion=desc, activo=True))
        db.commit()
        print("Centros de costo iniciales verificados")

        # 3. Importar catalogo Excel si existe
        excel_path = os.path.join(root_dir, "backend", "data", "inventario_materiales.xlsm")
        if not os.path.exists(excel_path):
            excel_path = os.path.join(root_dir, "inventario_materiales.xlsm")
            
        if os.path.exists(excel_path):
            print(f"Importando catálogo desde {excel_path}...")
            import_catalog(excel_path)
            print("Catálogo de productos importado exitosamente.")
        else:
            print("No se encontró archivo Excel para importación automática.")
            
    finally:
        db.close()

if __name__ == "__main__":
    init_cloud()
