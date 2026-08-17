import os
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import engine, Base, SessionLocal
from app.models import Usuario, CentroCosto, Categoria, Proveedor, Producto, Movimiento, DetalleMovimiento
from app.auth import get_password_hash

def init_database():
    print("==================================================")
    print("INICIALIZACION DE LA BASE DE DATOS")
    print("Proyecto: Minera Los Caballos - Control de Inventario")
    print("==================================================")
    
    print("\n[1/5] Creando tablas relacionales...")
    Base.metadata.create_all(bind=engine)
    print("  [OK] Tabla 'usuarios' (Control de Acceso y Roles)")
    print("  [OK] Tabla 'categorias' (Categorías de Productos)")
    print("  [OK] Tabla 'proveedores' (Registro y Datos Fiscales de Proveedores)")
    print("  [OK] Tabla 'centros_costo' (Áreas y Centros de Costo Minero)")
    print("  [OK] Tabla 'productos' (Catálogo Maestro y Stock PMP)")
    print("  [OK] Tabla 'movimientos' (Cabecera de Vales de Entrada/Salida)")
    print("  [OK] Tabla 'detalle_movimientos' (Detalle de Productos por Movimiento)")
    
    db = SessionLocal()
    try:
        # 1. Sembrar Admin
        print("\n[2/5] Verificando usuario administrador...")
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
        
        # 2. Sembrar Categorías Mineras
        print("\n[3/5] Sembrando Categorías de Productos...")
        categorias = [
            ("INSUMOS PRODUCTIVOS", "Reactivos y químicos de lixiviación (Cianuro, Cal, Ácidos, Bórax)"),
            ("EQUIPOS DE PROTECCION PERSONAL", "EPP, mascarillas KN95, protectores auditivos, guantes"),
            ("REPUESTOS MECANICOS", "Rodamientos, correas, bandas, niples, pernos, válvulas"),
            ("COMBUSTIBLES Y LUBRICANTES", "Gasoil, aceites hidráulicos, grasas de alta temperatura"),
            ("HERRAMIENTAS Y FERRETERIA", "Discos de corte, llaves, tornillería, cadenas, electrodos"),
            ("MATERIALES DE OPERACION", "Sacos mineros, bolsas de muestreo, empaques, precintos"),
            ("LABORATORIO Y ENSAYE", "Reactivos de análisis, crisoles, copelas, flux")
        ]
        for nom, desc in categorias:
            existente = db.query(Categoria).filter(Categoria.nombre == nom).first()
            if not existente:
                c = Categoria(nombre=nom, descripcion=desc, activo=True)
                db.add(c)
        db.commit()
        print(f"  [OK] {len(categorias)} Categorías sembradas.")
        
        # 3. Sembrar Proveedores
        print("\n[4/5] Sembrando Proveedores...")
        proveedores = [
            ("J-30123456-7", "QUIMICOS INDUSTRIALES DEL SUR C.A.", "QUIMISUR", "0414-1234567", "ventas@quimisur.com", "Zona Industrial El Callao", "Ing. Roberto Salazar"),
            ("J-30987654-1", "DISTRIBUIDORA DE COMBUSTIBLES Y LUBRICANTES GUAYANA", "DISCOM GUAYANA", "0424-7654321", "contacto@discomguayana.com", "Av. Principal Guasipati", "Lic. Mariana Blanco"),
            ("J-40112233-4", "FERRETERIA Y SUMINISTROS MINEROS EL DORADO C.A.", "SUMINISTROS EL DORADO", "0412-5558899", "ventas@suministroseldorado.com", "El Dorado, Edo. Bolívar", "Carlos Méndez"),
            ("J-40556677-8", "SEGURIDAD INDUSTRIAL Y EPP DE VENEZUELA", "SEGINPRO", "0416-3332211", "pedidos@seginpro.com", "Puerto Ordaz", "Elena Gómez")
        ]
        for rif, rz, nc, tel, email, dir_, cont in proveedores:
            existente = db.query(Proveedor).filter(Proveedor.documento_fiscal == rif).first()
            if not existente:
                p = Proveedor(
                    documento_fiscal=rif,
                    razon_social=rz,
                    nombre_comercial=nc,
                    telefono=tel,
                    correo=email,
                    direccion=dir_,
                    persona_contacto=cont,
                    activo=True
                )
                db.add(p)
        db.commit()
        print(f"  [OK] {len(proveedores)} Proveedores sembrados.")
        
        # 4. Sembrar Centros de Costo
        print("\n[5/5] Registrando Centros de Costo de Minera Los Caballos...")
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
        
        # Resumen
        print("\n==================================================")
        print("VERIFICACION EXITOSA DE LA BASE DE DATOS:")
        print(f"  • Usuarios Registrados: {db.query(Usuario).count()}")
        print(f"  • Categorías Creadas: {db.query(Categoria).count()}")
        print(f"  • Proveedores Registrados: {db.query(Proveedor).count()}")
        print(f"  • Centros de Costo Activos: {db.query(CentroCosto).count()}")
        print(f"  • Productos en Catálogo: {db.query(Producto).count()}")
        print(f"  • Movimientos Registrados: {db.query(Movimiento).count()}")
        print("==================================================")
        print("La base de datos está lista con proveedores y categorías.")
        
    finally:
        db.close()

if __name__ == "__main__":
    init_database()
