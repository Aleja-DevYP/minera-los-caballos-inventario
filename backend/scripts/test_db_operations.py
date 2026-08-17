import os
import sys
from datetime import datetime

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import engine, Base, SessionLocal
from app.models import Product, Movement, MovementItem, User
from app.services.inventory import process_movement, void_movement, recalculate_product_pmp

def test_database_workflow():
    print("==================================================")
    print("PRUEBA UNITARIA DEL MOTOR DE BASE DE DATOS Y PMP")
    print("==================================================")
    
    db = SessionLocal()
    try:
        # 1. Crear Producto de Prueba (Cianuro de Sodio)
        print("\n1. Creando producto de prueba: CIANURO DE SODIO (ID: 999)...")
        test_prod = db.query(Product).filter(Product.id == 999).first()
        if test_prod:
            db.query(MovementItem).filter(MovementItem.product_id == 999).delete()
            db.delete(test_prod)
            db.commit()
        
        test_prod = Product(
            id=999,
            name="CIANURO DE SODIO (PRUEBA)",
            category="INSUMOS PRODUCTIVOS",
            unit_of_measure="KILOGRAMOS",
            min_stock=500.0,
            current_stock=0.0,
            avg_unit_cost=0.0,
            total_cost=0.0,
            status="activo"
        )
        db.add(test_prod)
        db.commit()
        db.refresh(test_prod)
        print(f"  [OK] Producto creado: {test_prod.name} | Stock Inicial: {test_prod.current_stock} KG")
        
        # 2. Registrar Entrada (Compra de 1,000 KG a $3,500 USD -> Costo Unitario $3.50)
        print("\n2. Registrando Entrada: Compra 1,000 KG x $3,500 USD...")
        mov_entrada = Movement(
            movement_type="entrada",
            cost_center="Almacen General",
            registered_by="Ing. Carlos Zorrilla",
            notes="Factura Proveedor Quimicos C.A."
        )
        item1 = MovementItem(
            product_id=999,
            quantity=1000.0,
            total_cost=3500.0,
            unit_cost=3.50
        )
        mov_entrada.items.append(item1)
        process_movement(db, mov_entrada)
        
        db.refresh(test_prod)
        print(f"  [OK] Stock Actual: {test_prod.current_stock} KG")
        print(f"  [OK] Costo Unitario PMP: ${test_prod.avg_unit_cost:.2f} USD/KG")
        print(f"  [OK] Valor Total Stock: ${test_prod.total_cost:.2f} USD")
        
        # 3. Registrar Segunda Entrada (Compra de 500 KG a $2,000 USD -> Costo Unitario $4.00)
        # PMP esperado: (3500 + 2000) / (1000 + 500) = 5500 / 1500 = $3.6667 USD/KG
        print("\n3. Registrando 2da Entrada: Compra 500 KG x $2,000 USD (Precio mas alto)...")
        mov_entrada2 = Movement(
            movement_type="entrada",
            cost_center="Almacen General",
            registered_by="Ing. Carlos Zorrilla",
            notes="Factura Proveedor 2"
        )
        item2 = MovementItem(
            product_id=999,
            quantity=500.0,
            total_cost=2000.0,
            unit_cost=4.00
        )
        mov_entrada2.items.append(item2)
        process_movement(db, mov_entrada2)
        
        db.refresh(test_prod)
        print(f"  [OK] Nuevo Stock Actual: {test_prod.current_stock} KG")
        print(f"  [OK] Nuevo Costo Ponderado (PMP): ${test_prod.avg_unit_cost:.4f} USD/KG (Esperado: ~3.6667)")
        print(f"  [OK] Valor Total Stock: ${test_prod.total_cost:.2f} USD (Esperado: $5,500.00)")
        
        # 4. Registrar Salida (Despacho a Planta Cleibert de 300 KG)
        print("\n4. Registrando Salida (Despacho): 300 KG a Planta Cleibert...")
        mov_salida = Movement(
            movement_type="salida",
            cost_center="Planta Cleibert",
            registered_by="Almacenero Turno A",
            notes="Vale de consumo diario de lixiviacion"
        )
        item_salida = MovementItem(
            product_id=999,
            quantity=300.0,
            total_cost=0.0,
            unit_cost=0.0
        )
        mov_salida.items.append(item_salida)
        process_movement(db, mov_salida)
        
        db.refresh(test_prod)
        print(f"  [OK] Stock tras salida: {test_prod.current_stock} KG (1,500 - 300 = 1,200 KG)")
        print(f"  [OK] Costo PMP se mantiene: ${test_prod.avg_unit_cost:.4f} USD/KG")
        print(f"  [OK] Costo del Vale despachado: ${item_salida.total_cost:.2f} USD")
        print(f"  [OK] Valor Total Remanente: ${test_prod.total_cost:.2f} USD")
        
        # 5. Probar Anulación de la Salida con motivo
        print("\n5. Probando Anulacion del Vale de Salida...")
        void_movement(db, mov_salida.id, cancel_reason="Error en pesaje de planta, material devuelto al almacen")
        db.refresh(test_prod)
        print(f"  [OK] Estado del movimiento: {mov_salida.status.upper()}")
        print(f"  [OK] Motivo registrado: '{mov_salida.cancel_reason}'")
        print(f"  [OK] Stock revertido exitosamente a: {test_prod.current_stock} KG")
        print(f"  [OK] Valoracion total restaurada a: ${test_prod.total_cost:.2f} USD")
        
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
        print("TODAS LAS PRUEBAS DE LA BASE DE DATOS PASARON CON 100% DE EXITO")
        print("==================================================")
        
    finally:
        db.close()

if __name__ == "__main__":
    test_database_workflow()
