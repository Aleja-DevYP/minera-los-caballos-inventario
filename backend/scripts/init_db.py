import os
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import engine, Base, SessionLocal
from app.models import Usuario, CentroCosto, Producto, Movimiento, DetalleMovimiento
from app.auth import get_password_hash

def init_database():
    print("==================================================")
    print("INICIALIZACION DE LA BASE DE DATOS")
    print("Proyecto: Minera Los Caballos - Control de Inventario")
    print("==================================================")
    
    print("\n[1/3] Creando tablas relacionales en espanol...")
    Base.metadata.create_all(bind=engine)
    print("  [OK] Tabla 'usuarios' (Control de Acceso y Roles)")
    print("  [OK] Tabla 'centros_costo' (Areas y Centros de Costo Minero)")
    print("  [OK] Tabla 'productos' (Catalogo Maestro y Stock PMP)")
    print("  [OK] Tabla 'movimientos' (Cabecera de Vales de Entrada/Salida)")
    print("  [OK] Tabla 'detalle_movimientos' (Detalle de Productos por Movimiento)")
    
    db = SessionLocal()
    try:
        print("\n[2/3] Verificando usuario administrador...")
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
            print("  [OK] Usuario Administrador creado: admin (Clave: admin123)")
        else:
            print("  [OK] Usuario Administrador ya existente.")
        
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
            existing = db.query(CentroCosto).filter(CentroCosto.nombre == name).first()
            if not existing:
                cc = CentroCosto(nombre=name, descripcion=desc, activo=True)
                db.add(cc)
        db.commit()
        print(f"  [OK] {len(cost_centers)} Centros de Costo sembrados.")
        
        users_count = db.query(Usuario).count()
        cc_count = db.query(CentroCosto).count()
        products_count = db.query(Producto).count()
        movements_count = db.query(Movimiento).count()
        
        print("\n==================================================")
        print("VERIFICACION EXITOSA DE LA BASE DE DATOS:")
        print(f"  • Usuarios Registrados: {users_count}")
        print(f"  • Centros de Costo Activos: {cc_count}")
        print(f"  • Productos en Catalogo: {products_count}")
        print(f"  • Movimientos Registrados: {movements_count}")
        print("==================================================")
        print("La base de datos esta lista y estructurada en espanol.")
        
    finally:
        db.close()

if __name__ == "__main__":
    init_database()
