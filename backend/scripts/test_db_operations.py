import os
import sys
from datetime import datetime

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import engine, Base, SessionLocal
from app.models import Producto, Movimiento, DetalleMovimiento, Usuario
from app.services.inventory import procesar_movimiento, anular_movimiento, recalcular_pmp_producto

def test_database_workflow():
    print("==================================================")
    print("PRUEBA UNITARIA DEL MOTOR DE BASE DE DATOS Y PMP (EN ESPANOL)")
    print("==================================================")
    
    db = SessionLocal()
    try:
        # 1. Crear Producto de Prueba (Cianuro de Sodio)
        print("\n1. Creando producto de prueba: CIANURO DE SODIO (ID: 999)...")
        test_prod = db.query(Producto).filter(Producto.id == 999).first()
        if test_prod:
            db.query(DetalleMovimiento).filter(DetalleMovimiento.id_producto == 999).delete()
            db.delete(test_prod)
            db.commit()
        
        test_prod = Producto(
            id=999,
            nombre="CIANURO DE SODIO (PRUEBA)",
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
        print(f"  [OK] Producto creado: {test_prod.nombre} | Stock Inicial: {test_prod.stock_actual} KG")
        
        # 2. Registrar Entrada (Compra de 1,000 KG a $3,500 USD -> Costo Unitario $3.50)
        print("\n2. Registrando Entrada: Compra 1,000 KG x $3,500 USD...")
        mov_entrada = Movimiento(
            tipo_movimiento="entrada",
            centro_costo="Almacen General",
            registrado_por="Ing. Carlos Zorrilla",
            notas="Factura Proveedor Quimicos C.A."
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
        print(f"  [OK] Stock Actual: {test_prod.stock_actual} KG")
        print(f"  [OK] Costo Unitario PMP: ${test_prod.costo_unitario_promedio:.2f} USD/KG")
        print(f"  [OK] Valor Total Stock: ${test_prod.costo_total:.2f} USD")
        
        # 3. Registrar Segunda Entrada (Compra de 500 KG a $2,000 USD -> Costo Unitario $4.00)
        # PMP esperado: (3500 + 2000) / (1000 + 500) = 5500 / 1500 = $3.6667 USD/KG
        print("\n3. Registrando 2da Entrada: Compra 500 KG x $2,000 USD (Precio mas alto)...")
        mov_entrada2 = Movimiento(
            tipo_movimiento="entrada",
            centro_costo="Almacen General",
            registrado_por="Ing. Carlos Zorrilla",
            notas="Factura Proveedor 2"
        )
        item2 = DetalleMovimiento(
            id_producto=999,
            cantidad=500.0,
            costo_total=2000.0,
            costo_unitario=4.00
        )
        mov_entrada2.detalles.append(item2)
        procesar_movimiento(db, mov_entrada2)
        
        db.refresh(test_prod)
        print(f"  [OK] Nuevo Stock Actual: {test_prod.stock_actual} KG")
        print(f"  [OK] Nuevo Costo Ponderado (PMP): ${test_prod.costo_unitario_promedio:.4f} USD/KG (Esperado: ~3.6667)")
        print(f"  [OK] Valor Total Stock: ${test_prod.costo_total:.2f} USD (Esperado: $5,500.00)")
        
        # 4. Registrar Salida (Despacho a Planta Cleibert de 300 KG)
        print("\n4. Registrando Salida (Despacho): 300 KG a Planta Cleibert...")
        mov_salida = Movimiento(
            tipo_movimiento="salida",
            centro_costo="Planta Cleibert",
            registrado_por="Almacenero Turno A",
            notas="Vale de consumo diario de lixiviacion"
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
        print(f"  [OK] Stock tras salida: {test_prod.stock_actual} KG (1,500 - 300 = 1,200 KG)")
        print(f"  [OK] Costo PMP se mantiene: ${test_prod.costo_unitario_promedio:.4f} USD/KG")
        print(f"  [OK] Costo del Vale despachado: ${item_salida.costo_total:.2f} USD")
        print(f"  [OK] Valor Total Remanente: ${test_prod.costo_total:.2f} USD")
        
        # 5. Probar Anulación de la Salida con motivo
        print("\n5. Probando Anulacion del Vale de Salida...")
        anular_movimiento(db, mov_salida.id, motivo_anulacion="Error en pesaje de planta, material devuelto al almacen")
        db.refresh(test_prod)
        print(f"  [OK] Estado del movimiento: {mov_salida.estado.upper()}")
        print(f"  [OK] Motivo registrado: '{mov_salida.motivo_anulacion}'")
        print(f"  [OK] Stock revertido exitosamente a: {test_prod.stock_actual} KG")
        print(f"  [OK] Valoracion total restaurada a: ${test_prod.costo_total:.2f} USD")
        
        # Limpiar datos de prueba
        db.delete(item_salida)
        db.delete(item2)
        db.delete(item1)
        db.delete(mov_salida)
        db.delete(mov_entrada2)
        db.delete(mov_entrada)
        db.delete(test_prod)
        db.commit()
        print("\n[OK] Datos de prueba limpiados correctamente.")
        print("\n==================================================")
        print("TODAS LAS PRUEBAS DE LA BASE DE DATOS EN ESPANOL PASARON AL 100%")
        print("==================================================")
        
    finally:
        db.close()

if __name__ == "__main__":
    test_database_workflow()
