import os
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import engine, Base, SessionLocal
from app.models import User, CostCenter, Product, Movement, MovementItem
from app.auth import get_password_hash

def init_database():
    print("==================================================")
    print("INICIALIZACION DE LA BASE DE DATOS")
    print("Proyecto: Minera Los Caballos - Control de Inventario")
    print("==================================================")
    
    # 1. Crear todas las tablas en la Base de Datos
    print("\n[1/3] Creando tablas relacionales...")
    Base.metadata.create_all(bind=engine)
    print("  [OK] Tabla 'users' (Control de Acceso y Roles)")
    print("  [OK] Tabla 'cost_centers' (Areas y Centros de Costo Minero)")
    print("  [OK] Tabla 'products' (Catalogo Maestro y Stock PMP)")
    print("  [OK] Tabla 'movements' (Cabecera de Vales de Entrada/Salida)")
    print("  [OK] Tabla 'movement_items' (Detalle de Productos por Movimiento)")
    
    db = SessionLocal()
    try:
        # 2. Sembrar Usuario Administrador por Defecto
        print("\n[2/3] Verificando usuario administrador...")
        admin = db.query(User).filter(User.username == "admin").first()
        if not admin:
            admin = User(
                username="admin",
                full_name="Ing. Carlos Zorrilla",
                email="carlos.zorrilla@mineraloscaballos.com",
                hashed_password=get_password_hash("admin123"),
                role="admin",
                is_active=True
            )
            db.add(admin)
            db.commit()
            print("  [OK] Usuario Administrador creado: admin (Clave: admin123)")
        else:
            print("  [OK] Usuario Administrador ya existente.")
        
        # 3. Sembrar Centros de Costo / Areas Operativas de la Mina
        print("\n[3/3] Registrando Centros de Costo de Minera Los Caballos...")
        cost_centers = [
            ("Planta Cleibert", "Area de procesamiento y trituracion de mineral"),
            ("Planta Supervisor Sosa", "Supervision de planta y lixiviacion"),
            ("Serv. Generales", "Mantenimiento, taller e infraestructura general"),
            ("Jumbo 325", "Maquinaria pesada de perforacion subterranea"),
            ("Laboratorio", "Laboratorio quimico y ensaye de muestras"),
            ("Transporte de Personal", "Flota de autobuses y logistica"),
            ("Camion de Almaz", "Camiones de volteo y acarreo de mineral"),
            ("Mina Subterranea", "Frente de avance y extraccion de galerias")
        ]
        
        for name, desc in cost_centers:
            existing = db.query(CostCenter).filter(CostCenter.name == name).first()
            if not existing:
                cc = CostCenter(name=name, description=desc, is_active=True)
                db.add(cc)
        db.commit()
        print(f"  [OK] {len(cost_centers)} Areas y Centros de Costo sembrados.")
        
        # Resumen final de comprobacion
        users_count = db.query(User).count()
        cc_count = db.query(CostCenter).count()
        products_count = db.query(Product).count()
        movements_count = db.query(Movement).count()
        
        print("\n==================================================")
        print("VERIFICACION EXITOSA DE LA BASE DE DATOS:")
        print(f"  • Usuarios Registrados: {users_count}")
        print(f"  • Centros de Costo Activos: {cc_count}")
        print(f"  • Productos en Catalogo: {products_count}")
        print(f"  • Movimientos Registrados: {movements_count}")
        print("==================================================")
        print("La base de datos esta lista y estructurada.")
        
    finally:
        db.close()

if __name__ == "__main__":
    init_database()
