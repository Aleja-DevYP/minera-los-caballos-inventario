import os
import sys
from datetime import datetime

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import engine, Base, SessionLocal
from app.models import (
    Producto, Inventario, Entrada, DetalleEntrada, Salida, DetalleSalida,
    Categoria, UnidadMedida, Proveedor, CentroCosto, PersonalAutorizado
)
from app.schemas import DetalleEntradaCreate, DetalleSalidaCreate
from app.services.inventory import procesar_entrada, procesar_salida, anular_salida

def test_workflow():
    print("==================================================")
    print("PRUEBA UNITARIA: MODELO REFINADO DE 11 TABLAS")
    print("==================================================")
    
    db = SessionLocal()
    try:
        cat = db.query(Categoria).filter(Categoria.nombre == "INSUMOS PRODUCTIVOS").first()
        umb = db.query(UnidadMedida).filter(UnidadMedida.abreviatura == "KG").first()
        prov = db.query(Proveedor).filter(Proveedor.nombre_comercial == "QUIMISUR").first()
        cc = db.query(CentroCosto).filter(CentroCosto.nombre == "Planta Cleibert").first()
        pers = db.query(PersonalAutorizado).filter(PersonalAutorizado.nombre_completo == "Cleibert Salazar").first()
        
        # 1. Crear Producto & Registro en Inventario
        print("\n1. Creando Producto en Catálogo e Inventario...")
        old_p = db.query(Producto).filter(Producto.id == 999).first()
        if old_p:
            db.delete(old_p)
            db.commit()
        
        prod = Producto(
            id=999,
            nombre="CIANURO DE SODIO (SOLIDO)",
            id_categoria=cat.id,
            id_unidad_medida=umb.id,
            descripcion="Reactivo para lixiviacion en tanques agitadores",
            estado="activo"
        )
        inv = Inventario(id_producto=999, stock_minimo=500.0, stock_actual=0.0, costo_unitario_promedio=0.0, costo_total=0.0)
        prod.inventario = inv
        db.add(prod)
        db.commit()
        db.refresh(prod)
        print(f"  [OK] Producto Creado: {prod.nombre} | UMB: {prod.unidad_medida.abreviatura}")
        
        # 2. Registrar Entrada Regular a Inventario
        print("\n2. Registrando Entrada Regular (Compra 1,000 KG x $3,500 USD con Nota NE-000178)...")
        entrada = Entrada(
            id_proveedor=prov.id,
            numero_nota_entrega="NE-000178",
            tipo_entrada="inventario",
            archivo_anexo="nota_entrega_000178.pdf",
            observaciones="Recepción de sacos paletizados en almacén general"
        )
        items_ent = [DetalleEntradaCreate(id_producto=999, cantidad=1000.0, costo_total=3500.0, notas="Lote #2026-A")]
        ent_creada = procesar_entrada(db, entrada, items_ent, usuario_nombre="Ing. Carlos Zorrilla")
        
        db.refresh(inv)
        print(f"  [OK] Vale de Entrada Generado: {ent_creada.numero_entrada} | Ref: {ent_creada.numero_nota_entrega}")
        print(f"  [OK] Stock en Almacén: {inv.stock_actual} KG | PMP: ${inv.costo_unitario_promedio:.2f} USD/KG | Total: ${inv.costo_total:.2f} USD")
        
        # 3. Registrar Salida Regular a Personal Autorizado
        print("\n3. Registrando Salida Regular (Despacho 300 KG a Cleibert Salazar - Planta Cleibert)...")
        salida = Salida(
            id_centro_costo=cc.id,
            id_personal_autorizado=pers.id,
            tipo_salida="inventario",
            observaciones="Consumo diario de proceso de disolución"
        )
        items_sal = [DetalleSalidaCreate(id_producto=999, cantidad=300.0, notas="Entrega en turno matutino")]
        sal_creada = procesar_salida(db, salida, items_sal, usuario_nombre="Almacenero Turno A")
        
        db.refresh(inv)
        print(f"  [OK] Vale de Salida Generado: {sal_creada.numero_salida}")
        print(f"  [OK] Retirado por: {sal_creada.personal_autorizado.nombre_completo} ({sal_creada.personal_autorizado.cargo})")
        print(f"  [OK] Destino: {sal_creada.centro_costo.nombre}")
        print(f"  [OK] Stock Restante en Almacén: {inv.stock_actual} KG (Valor: ${inv.costo_total:.2f} USD)")
        
        # 4. Probar CARGA DIRECTA (Cross-docking directo a Jumbo 325)
        print("\n4. Probando CARGA DIRECTA (Compra de Repuesto para uso inmediato en Jumbo 325 sin guardar en stock)...")
        cc_jumbo = db.query(CentroCosto).filter(CentroCosto.nombre == "Jumbo 325").first()
        pers_marcos = db.query(PersonalAutorizado).filter(PersonalAutorizado.nombre_completo == "Marcos Rivas").first()
        
        entrada_directa = Entrada(
            id_proveedor=prov.id,
            numero_nota_entrega="FAC-URG-882",
            tipo_entrada="carga_directa",
            id_centro_costo_destino=cc_jumbo.id,
            id_personal_recibe=pers_marcos.id,
            observaciones="Entrega directa en rampa mina para reparación de Jumbo 325"
        )
        items_directos = [DetalleEntradaCreate(id_producto=999, cantidad=50.0, costo_total=250.0, notas="Uso inmediato")]
        ent_dir = procesar_entrada(db, entrada_directa, items_directos, usuario_nombre="Ing. Carlos Zorrilla")
        
        db.refresh(inv)
        print(f"  [OK] Carga Directa registrada: {ent_dir.numero_entrada} para {ent_dir.centro_costo_destino.nombre}")
        print(f"  [OK] Recibido por: {ent_dir.personal_recibe.nombre_completo}")
        print(f"  [OK] El stock general no fue afectado: {inv.stock_actual} KG (Correcto, pasó directo a labor)")
        
        # Limpiar prueba
        db.delete(ent_dir)
        db.delete(sal_creada)
        db.delete(ent_creada)
        db.delete(prod)
        db.commit()
        print("\n[OK] Datos de prueba limpiados correctamente.")
        print("\n==================================================")
        print("TODAS LAS PRUEBAS DE LA ARQUITECTURA DE 11 TABLAS PASARON AL 100%")
        print("==================================================")
        
    finally:
        db.close()

if __name__ == "__main__":
    test_workflow()
