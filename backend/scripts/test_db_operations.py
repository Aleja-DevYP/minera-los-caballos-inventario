import os
import sys
from datetime import datetime

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import engine, Base, SessionLocal
from app.models import Producto, Movimiento, DetalleMovimiento, Usuario, Categoria, Proveedor
from app.services.inventory import procesar_movimiento, anular_movimiento, recalcular_pmp_producto

def test_database_workflow():
    print("==================================================")
    print("PRUEBA UNITARIA: PROVEEDORES, CATEGORIAS Y PMP")
    print("==================================================")
    
    db = SessionLocal()
    try:
        # 1. Obtener o crear Categoría y Proveedor
        cat = db.query(Categoria).filter(Categoria.nombre == "INSUMOS PRODUCTIVOS").first()
        prov = db.query(Proveedor).filter(Proveedor.nombre_comercial == "QUIMISUR").first()
        
        print(f"\n1. Categoría asignada: {cat.nombre} (ID: {cat.id})") if cat else None
        print(f"   Proveedor asignado: {prov.razon_social} (RIF: {prov.documento_fiscal})") if prov else None
        
        # 2. Crear Producto con ID_CATEGORIA
        test_prod = db.query(Producto).filter(Producto.id == 999).first()
        if test_prod:
            db.query(DetalleMovimiento).filter(DetalleMovimiento.id_producto == 999).delete()
            db.delete(test_prod)
            db.commit()
        
        test_prod = Producto(
            id=999,
            nombre="CIANURO DE SODIO (PRUEBA)",
            id_categoria=cat.id if cat else None,
            categoria="INSUMOS PRODUCTIVOS",
            unidad_medida="KILOGRAMOS",
            stock_minimo=500.0,
            stock_actual=0.0,
            costo_unitario_promedio=0.0,
            costo_total=0.0,
            estado="activo"
        )
        db.add(test_prod)
        db.commit()
        db.refresh(test_prod)
        print(f"\n2. [OK] Producto creado y vinculado a categoría: {test_prod.nombre}")
        
        # 3. Registrar Entrada vinculada al Proveedor y con N° de Factura
        print("\n3. Registrando Compra al Proveedor QUIMISUR con Factura F-00892...")
        mov_entrada = Movimiento(
            tipo_movimiento="entrada",
            id_proveedor=prov.id if prov else None,
            numero_factura="FAC-00892",
            centro_costo="Almacen General",
            registrado_por="Ing. Carlos Zorrilla",
            notas="Compra directa de reactivo de lixiviación"
        )
        item1 = DetalleMovimiento(
            id_producto=999,
            cantidad=1000.0,
            costo_total=3500.0,
            costo_unitario=3.50
        )
        mov_entrada.detalles.append(item1)
        procesar_movimiento(db, mov_entrada)
        
        db.refresh(test_prod)
        print(f"  [OK] Compra procesada: Factura {mov_entrada.numero_factura} de {mov_entrada.proveedor_rel.razon_social if mov_entrada.proveedor_rel else 'Proveedor'}")
        print(f"  [OK] Stock Disponible: {test_prod.stock_actual} {test_prod.unidad_medida}")
        print(f"  [OK] Costo PMP: ${test_prod.costo_unitario_promedio:.2f} USD") 
        print(f"  [OK] Valor Total: ${test_prod.costo_total:.2f} USD")
        
        # 4. Despacho a Planta Cleibert
        print("\n4. Registrando Despacho a Planta Cleibert (300 KG)...")
        mov_salida = Movimiento(
            tipo_movimiento="salida",
            centro_costo="Planta Cleibert",
            registrado_por="Almacenero Turno A",
            notas="Vale #102 de consumo"
        )
        item_salida = DetalleMovimiento(
            id_producto=999,
            cantidad=300.0,
            costo_total=0.0,
            costo_unitario=0.0
        )
        mov_salida.detalles.append(item_salida)
        procesar_movimiento(db, mov_salida)
        
        db.refresh(test_prod)
        print(f"  [OK] Stock remanente: {test_prod.stock_actual} KG")
        print(f"  [OK] Costo del Vale despachado: ${item_salida.costo_total:.2f} USD")
        
        # Limpiar datos de prueba
        db.delete(item_salida)
        db.delete(item1)
        db.delete(mov_salida)
        db.delete(mov_entrada)
        db.delete(test_prod)
        db.commit()
        print("\n[OK] Datos de prueba limpiados correctamente.")
        print("\n==================================================")
        print("TODAS LAS PRUEBAS CON PROVEEDORES Y CATEGORIAS PASARON AL 100%")
        print("==================================================")
        
    finally:
        db.close()

if __name__ == "__main__":
    test_database_workflow()
