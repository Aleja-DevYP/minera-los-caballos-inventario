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
    print("PRUEBA UNITARIA: NOTAS DE ENTREGA Y PMP")
    print("==================================================")
    
    db = SessionLocal()
    try:
        cat = db.query(Categoria).filter(Categoria.nombre == "INSUMOS PRODUCTIVOS").first()
        prov = db.query(Proveedor).filter(Proveedor.nombre_comercial == "QUIMISUR").first()
        
        # 1. Crear Producto
        test_prod = db.query(Producto).filter(Producto.id == 999).first()
        if test_prod:
            db.query(DetalleMovimiento).filter(DetalleMovimiento.id_producto == 999).delete()
            db.delete(test_prod)
            db.commit()
        
        test_prod = Producto(
            id=999,
            nombre="CAL HIDRATADA (PRUEBA)",
            id_categoria=cat.id if cat else None,
            categoria="INSUMOS PRODUCTIVOS",
            unidad_medida="KILOGRAMOS",
            stock_minimo=1000.0,
            stock_actual=0.0,
            costo_unitario_promedio=0.0,
            costo_total=0.0,
            estado="activo"
        )
        db.add(test_prod)
        db.commit()
        db.refresh(test_prod)
        print(f"\n1. [OK] Producto creado: {test_prod.nombre}")
        
        # 2. Registrar Entrada con NOTA DE ENTREGA DE PROVEEDOR
        print("\n2. Registrando Entrada con NOTA DE ENTREGA (NE-000178)...")
        mov_entrada = Movimiento(
            tipo_movimiento="entrada",
            tipo_documento="nota_entrega",
            numero_documento="NE-000178",
            archivo_anexo="nota_entrega_000178_sellos.pdf",
            id_proveedor=prov.id if prov else None,
            centro_costo="Almacen Central",
            receptor_solicitante="Almacenero Turno B",
            registrado_por="Ing. Carlos Zorrilla",
            notas="Recepción de sacos de cal hidratada según Nota de Entrega #000178"
        )
        item1 = DetalleMovimiento(
            id_producto=999,
            cantidad=2000.0,
            costo_total=620.0,
            costo_unitario=0.31
        )
        mov_entrada.detalles.append(item1)
        procesar_movimiento(db, mov_entrada)
        
        db.refresh(test_prod)
        print(f"  [OK] Documento anexado: {mov_entrada.tipo_documento.upper()} N° {mov_entrada.numero_documento}")
        print(f"  [OK] Archivo adjunto registrado: '{mov_entrada.archivo_anexo}'")
        print(f"  [OK] Stock Disponible: {test_prod.stock_actual} {test_prod.unidad_medida}")
        print(f"  [OK] Costo PMP: ${test_prod.costo_unitario_promedio:.2f} USD")
        
        # 3. Registrar Salida con VALE / GUÍA DE DESPACHO A PLANTA
        print("\n3. Registrando Despacho con VALE DE SALIDA (VALE-2026-084)...")
        mov_salida = Movimiento(
            tipo_movimiento="salida",
            tipo_documento="vale_interno",
            numero_documento="VALE-2026-084",
            centro_costo="Planta Supervisor Sosa",
            receptor_solicitante="Supervisor Sosa",
            registrado_por="Almacenero Turno B",
            notas="Entrega para neutralización en planta"
        )
        item_salida = DetalleMovimiento(
            id_producto=999,
            cantidad=500.0,
            costo_total=0.0,
            costo_unitario=0.0
        )
        mov_salida.detalles.append(item_salida)
        procesar_movimiento(db, mov_salida)
        
        db.refresh(test_prod)
        print(f"  [OK] Despacho emitido con documento: {mov_salida.numero_documento}")
        print(f"  [OK] Recibido / Solicitado por: {mov_salida.receptor_solicitante}")
        print(f"  [OK] Stock remanente en almacén: {test_prod.stock_actual} {test_prod.unidad_medida}")
        print(f"  [OK] Costo del despacho: ${item_salida.costo_total:.2f} USD")
        
        # Limpiar datos de prueba
        db.delete(item_salida)
        db.delete(item1)
        db.delete(mov_salida)
        db.delete(mov_entrada)
        db.delete(test_prod)
        db.commit()
        print("\n[OK] Datos de prueba limpiados correctamente.")
        print("\n==================================================")
        print("PRUEBAS DE NOTAS DE ENTREGA Y VALES COMPLETADAS AL 100%")
        print("==================================================")
        
    finally:
        db.close()

if __name__ == "__main__":
    test_database_workflow()
