import os
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import engine, Base, SessionLocal
from app.models import (
    Usuario, Categoria, UnidadMedida, Proveedor, CentroCosto,
    PersonalAutorizado, Producto, Inventario, Entrada, DetalleEntrada, Salida, DetalleSalida
)
from app.auth import get_password_hash

def init_database():
    print("==================================================")
    print("INICIALIZACION DE BASE DE DATOS (11 TABLAS)")
    print("Proyecto: Minera Los Caballos - Control de Inventario")
    print("==================================================")
    
    print("\n[1/6] Creando tablas relacionales...")
    Base.metadata.create_all(bind=engine)
    print("  [OK] 11 Tablas creadas exitosamente.")
    
    db = SessionLocal()
    try:
        # 1. Admin
        print("\n[2/6] Verificando usuario administrador...")
        admin = db.query(Usuario).filter(Usuario.nombre_usuario == "admin").first()
        if not admin:
            admin = Usuario(
                nombre_usuario=os.getenv("ADMIN_USER", "admin"),
                nombre_completo=os.getenv("ADMIN_NAME", "Administrador"),
                correo=os.getenv("ADMIN_EMAIL", "admin@example.com"),
                contrasena_hash=get_password_hash(os.getenv("ADMIN_PASSWORD", "admin123")),
                rol="admin",
                activo=True
            )
            db.add(admin)
            db.commit()
            print("  [OK] Usuario Administrador creado (cambia la clave en produccion)")
        
        # 2. Unidades de Medida
        print("\n[3/6] Sembrando Unidades de Medida...")
        unidades = [
            ("KILOGRAMO", "KG"), ("LITRO", "LTS"), ("UNIDAD", "UND"), ("METRO", "MTS"),
            ("PAR", "PAR"), ("SACO", "SC"), ("TAMBOR", "TMB"), ("PAQUETE", "PQT"),
            ("ROLLO", "RLL"), ("CAJA", "CJ")
        ]
        for nom, abrv in unidades:
            if not db.query(UnidadMedida).filter(UnidadMedida.abreviatura == abrv).first():
                db.add(UnidadMedida(nombre=nom, abreviatura=abrv, activo=True))
        db.commit()
        print(f"  [OK] {len(unidades)} Unidades de Medida sembradas.")
        
        # 3. Categorías
        print("\n[4/6] Sembrando Categorías...")
        categorias = [
            ("INSUMOS PRODUCTIVOS", "Reactivos y quimicos de lixiviacion (Cianuro, Cal, Acidos, Borax)"),
            ("EQUIPOS DE PROTECCION PERSONAL", "EPP, mascarillas KN95, protectores auditivos, guantes"),
            ("REPUESTOS MECANICOS", "Rodamientos, correas, bandas, niples, pernos, valvulas"),
            ("COMBUSTIBLES Y LUBRICANTES", "Gasoil, aceites hidraulicos, grasas de alta temperatura"),
            ("HERRAMIENTAS Y FERRETERIA", "Discos de corte, llaves, tornilleria, cadenas, electrodos"),
            ("MATERIALES DE OPERACION", "Sacos mineros, bolsas de muestreo, empaques, precintos"),
            ("LABORATORIO Y ENSAYE", "Reactivos de analisis, crisoles, copelas, flux")
        ]
        for nom, desc in categorias:
            if not db.query(Categoria).filter(Categoria.nombre == nom).first():
                db.add(Categoria(nombre=nom, descripcion=desc, activo=True))
        db.commit()
        print(f"  [OK] {len(categorias)} Categorías sembradas.")
        
        # 4. Centros de Costo & Personal Autorizado
        print("\n[5/6] Sembrando Centros de Costo y Personal Autorizado...")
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
        for nom, desc in cost_centers:
            if not db.query(CentroCosto).filter(CentroCosto.nombre == nom).first():
                db.add(CentroCosto(nombre=nom, descripcion=desc, activo=True))
        db.commit()
        
        personal = [
            ("V-15420111", "Cleibert Salazar", "Jefe de Planta de Trituracion", 1),
            ("V-18920444", "Supervisor Sosa", "Supervisor de Turno Lixiviacion", 2),
            ("V-14222333", "Juan Perez", "Mecanico Jefe de Taller", 3),
            ("V-20111222", "Marcos Rivas", "Operador Principal Jumbo 325", 4),
            ("V-17888999", "Lcda. Yelitza Gomez", "Jefa de Laboratorio Quimico", 5)
        ]
        for ced, nom, cargo, cc_id in personal:
            if not db.query(PersonalAutorizado).filter(PersonalAutorizado.cedula == ced).first():
                db.add(PersonalAutorizado(cedula=ced, nombre_completo=nom, cargo=cargo, id_centro_costo=cc_id, activo=True))
        db.commit()
        print("  [OK] Centros de Costo y Personal Autorizado sembrados.")
        
        # 5. Proveedores
        print("\n[6/6] Sembrando Proveedores...")
        proveedores = [
            ("J-30123456-7", "QUIMICOS INDUSTRIALES DEL SUR C.A.", "QUIMISUR", "0414-1234567", "ventas@quimisur.com", "Zona Industrial El Callao", "Ing. Roberto Salazar"),
            ("J-30987654-1", "DISTRIBUIDORA DE COMBUSTIBLES Y LUBRICANTES GUAYANA", "DISCOM GUAYANA", "0424-7654321", "contacto@discomguayana.com", "Av. Principal Guasipati", "Lic. Mariana Blanco"),
            ("J-40112233-4", "FERRETERIA Y SUMINISTROS MINEROS EL DORADO C.A.", "SUMINISTROS EL DORADO", "0412-5558899", "ventas@suministroseldorado.com", "El Dorado, Edo. Bolivar", "Carlos Mendez"),
            ("J-40556677-8", "SEGURIDAD INDUSTRIAL Y EPP DE VENEZUELA", "SEGINPRO", "0416-3332211", "pedidos@seginpro.com", "Puerto Ordaz", "Elena Gomez")
        ]
        for rif, rz, nc, tel, email, dir_, cont in proveedores:
            if not db.query(Proveedor).filter(Proveedor.documento_fiscal == rif).first():
                db.add(Proveedor(documento_fiscal=rif, razon_social=rz, nombre_comercial=nc, telefono=tel, correo=email, direccion=dir_, persona_contacto=cont, activo=True))
        db.commit()
        print("  [OK] Proveedores sembrados.")
        
        print("\n==================================================")
        print("VERIFICACION EXITOSA:")
        print(f"  • Usuarios: {db.query(Usuario).count()}")
        print(f"  • Unidades de Medida: {db.query(UnidadMedida).count()}")
        print(f"  • Categorías: {db.query(Categoria).count()}")
        print(f"  • Proveedores: {db.query(Proveedor).count()}")
        print(f"  • Centros de Costo: {db.query(CentroCosto).count()}")
        print(f"  • Personal Autorizado: {db.query(PersonalAutorizado).count()}")
        print(f"  • Productos: {db.query(Producto).count()}")
        print("==================================================")
        
    finally:
        db.close()

if __name__ == "__main__":
    init_database()
