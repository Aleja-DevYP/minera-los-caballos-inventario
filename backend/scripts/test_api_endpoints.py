import os
import sys
import json

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi.testclient import TestClient
from app.main import app
from app.database import Base, engine, SessionLocal
from app.models import Usuario, Producto, Inventario, Entrada, DetalleEntrada, Salida, DetalleSalida

client = TestClient(app)

def test_full_backend_logic():
    print("==================================================")
    print("TEST INTEGRAL DE LA LÓGICA DEL BACKEND (FASTAPI)")
    print("==================================================")
    
    # 1. Health Check
    res = client.get("/api/health")
    assert res.status_code == 200, f"Health check failed: {res.text}"
    print("\n1. [OK] Health Check del Servidor: Estado Activo y Saludable")
    
    # 2. Login y Autenticación JWT
    print("\n2. Probando Autenticación y Generación de Token JWT...")
    login_data = {"username": "admin", "password": "admin123"}
    res = client.post("/api/auth/login", data=login_data)
    assert res.status_code == 200, f"Login failed: {res.text}"
    token = res.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    print(f"  [OK] Login Exitoso. Token JWT generado para: {res.json()['usuario']['nombre_completo']}")
    
    # 3. Perfil de Usuario Protegido (/api/auth/me)
    res = client.get("/api/auth/me", headers=headers)
    assert res.status_code == 200
    print(f"  [OK] Endpoint protegido validado: Rol = {res.json()['rol']}")
    
    # 4. Maestros: Unidades de Medida y Categorías
    print("\n3. Consultando Maestros de Unidades de Medida y Categorías...")
    res_u = client.get("/api/units", headers=headers)
    assert res_u.status_code == 200
    print(f"  [OK] {len(res_u.json())} Unidades de Medida disponibles (KG, LTS, UND...)")
    
    res_c = client.get("/api/categories", headers=headers)
    assert res_c.status_code == 200
    print(f"  [OK] {len(res_c.json())} Categorías de Insumos disponibles")
    
    # 5. Maestros: Proveedores y Personal Autorizado
    print("\n4. Consultando Proveedores y Personal Autorizado...")
    res_p = client.get("/api/suppliers", headers=headers)
    assert res_p.status_code == 200
    prov_id = res_p.json()[0]["id"]
    prov_nom = res_p.json()[0]["razon_social"]
    print(f"  [OK] Proveedor seleccionado: {prov_nom} (ID: {prov_id})")
    
    res_pers = client.get("/api/personnel", headers=headers)
    assert res_pers.status_code == 200
    pers_id = res_pers.json()[0]["id"]
    pers_nom = res_pers.json()[0]["nombre_completo"]
    pers_cargo = res_pers.json()[0]["cargo"]
    pers_cc_id = res_pers.json()[0]["id_centro_costo"] or 1
    print(f"  [OK] Personal Autorizado: {pers_nom} ({pers_cargo}) | Destino ID: {pers_cc_id}")
    
    # 6. Crear Producto de Prueba Aislado (ID: 9999)
    print("\n5. Creando Producto de Prueba Aislado (ID: 9999)...")
    db = SessionLocal()
    db.query(DetalleSalida).filter(DetalleSalida.id_producto == 9999).delete()
    db.query(DetalleEntrada).filter(DetalleEntrada.id_producto == 9999).delete()
    old_p = db.query(Producto).filter(Producto.id == 9999).first()
    if old_p:
        db.delete(old_p)
        db.commit()
    db.close()
    
    prod_payload = {
        "id": 9999,
        "nombre": "REACTIVO DE PRUEBA TEST-API",
        "id_categoria": 1,
        "id_unidad_medida": 1, # KG
        "descripcion": "Reactivo creado para pruebas de API",
        "stock_minimo": 200.0,
        "estado": "activo"
    }
    res_prod = client.post("/api/products", json=prod_payload, headers=headers)
    assert res_prod.status_code == 200
    print(f"  [OK] Producto registrado: {res_prod.json()['nombre']} | Stock Inicial: {res_prod.json()['inventario']['stock_actual']} KG")
    
    # 7. Registrar Entrada Regular a Inventario (/api/entries)
    print("\n6. Registrando Entrada Regular (Compra: 1,000 KG x $3,500 USD, Nota: NE-000178)...")
    entrada_payload = {
        "id_proveedor": prov_id,
        "numero_nota_entrega": "NE-000178",
        "tipo_entrada": "inventario",
        "observaciones": "Recepción de sacos paletizados en almacén",
        "detalles": [
            {
                "id_producto": 9999,
                "cantidad": 1000.0,
                "costo_total": 3500.0,
                "notas": "Lote de importación Q-2026"
            }
        ]
    }
    res_ent = client.post("/api/entries", json=entrada_payload, headers=headers)
    assert res_ent.status_code == 200, f"Error en entrada: {res_ent.text}"
    ent_data = res_ent.json()
    ent_id = ent_data["id"]
    print(f"  [OK] Vale de Entrada Generado: {ent_data['numero_entrada']} | Ref: {ent_data['numero_nota_entrega']}")
    
    # Verificar PMP en el producto
    res_check = client.get("/api/products/9999", headers=headers)
    inv_check = res_check.json()["inventario"]
    assert inv_check["stock_actual"] == 1000.0
    print(f"  [OK] Stock Actual en Almacén: {inv_check['stock_actual']} KG")
    print(f"  [OK] Costo PMP Calculado: ${inv_check['costo_unitario_promedio']:.2f} USD/KG")
    print(f"  [OK] Valor Total en Bodega: ${inv_check['costo_total']:.2f} USD")
    
    # 8. Registrar CARGA DIRECTA (/api/entries)
    print("\n7. Registrando CARGA DIRECTA (Compra urgente para uso inmediato en Planta Cleibert)...")
    directa_payload = {
        "id_proveedor": prov_id,
        "numero_nota_entrega": "FAC-URG-9901",
        "tipo_entrada": "carga_directa",
        "id_centro_costo_destino": pers_cc_id,
        "id_personal_recibe": pers_id,
        "observaciones": "Entrega inmediata para reactivar circuito de cianuración",
        "detalles": [
            {
                "id_producto": 9999,
                "cantidad": 200.0,
                "costo_total": 700.0,
                "notas": "Pase directo a tolva"
            }
        ]
    }
    res_dir = client.post("/api/entries", json=directa_payload, headers=headers)
    assert res_dir.status_code == 200, f"Error en carga directa: {res_dir.text}"
    dir_data = res_dir.json()
    dir_id = dir_data["id"]
    print(f"  [OK] Vale de Carga Directa: {dir_data['numero_entrada']} ({dir_data['tipo_entrada'].upper()})")
    print(f"  [OK] Destino Inmediato: {dir_data['nombre_centro_costo_destino']} | Recibido por: {dir_data['nombre_personal_recibe']}")
    
    # Comprobar que la carga directa NO alteró el stock regular del almacén
    res_check2 = client.get("/api/products/9999", headers=headers)
    inv_check2 = res_check2.json()["inventario"]
    assert inv_check2["stock_actual"] == 1000.0, "La carga directa no debió modificar el stock de almacén"
    print(f"  [OK] Verificado: El stock regular se mantiene intacto en {inv_check2['stock_actual']} KG")
    
    # 9. Registrar Salida Regular (/api/exits)
    print("\n8. Registrando Salida Regular (Despacho 350 KG a Planta)...")
    salida_payload = {
        "id_centro_costo": pers_cc_id,
        "id_personal_autorizado": pers_id,
        "tipo_salida": "inventario",
        "observaciones": "Despacho para turno nocturno",
        "detalles": [
            {
                "id_producto": 9999,
                "cantidad": 350.0,
                "notas": "Sacos sellados"
            }
        ]
    }
    res_sal = client.post("/api/exits", json=salida_payload, headers=headers)
    assert res_sal.status_code == 200, f"Error en salida: {res_sal.text}"
    sal_data = res_sal.json()
    sal_id = sal_data["id"]
    print(f"  [OK] Vale de Salida Emitido: {sal_data['numero_salida']}")
    print(f"  [OK] Autorizado a: {sal_data['nombre_personal_autorizado']} | Destino: {sal_data['nombre_centro_costo']}")
    
    res_check3 = client.get("/api/products/9999", headers=headers)
    inv_check3 = res_check3.json()["inventario"]
    assert inv_check3["stock_actual"] == 650.0, f"Esperado 650 KG, obtenido {inv_check3['stock_actual']}"
    print(f"  [OK] Stock remanente en Almacén: {inv_check3['stock_actual']} KG (1000 - 350 = 650 KG)")
    print(f"  [OK] Valor Remanente: ${inv_check3['costo_total']:.2f} USD")
    
    # 10. Probar Validación de Stock Insuficiente
    print("\n9. Probando Protección de Stock Insuficiente (Intentar retirar 2,000 KG teniendo 650 KG)...")
    bad_salida = {
        "id_centro_costo": pers_cc_id,
        "id_personal_autorizado": pers_id,
        "tipo_salida": "inventario",
        "detalles": [{"id_producto": 9999, "cantidad": 2000.0}]
    }
    res_bad = client.post("/api/exits", json=bad_salida, headers=headers)
    assert res_bad.status_code == 400, "Debió rechazar por stock insuficiente"
    print(f"  [OK] Rechazado con mensaje de seguridad: '{res_bad.json()['detail']}'")
    
    # 11. Probar Anulación de Salida con Auditoría (/api/exits/{id}/void)
    print("\n10. Probando Anulación de Vale de Salida con motivo justificado...")
    anul_payload = {"motivo_anulacion": "Material devuelto intacto al almacén por suspensión de guardia"}
    res_anul = client.post(f"/api/exits/{sal_id}/void", json=anul_payload, headers=headers)
    assert res_anul.status_code == 200, f"Error anulando: {res_anul.text}"
    print(f"  [OK] Vale {sal_data['numero_salida']} ANULADO formalmente")
    
    res_check4 = client.get("/api/products/9999", headers=headers)
    inv_check4 = res_check4.json()["inventario"]
    assert inv_check4["stock_actual"] == 1000.0, "El stock debió restaurarse a 1000 KG"
    print(f"  [OK] Stock revertido automáticamente a: {inv_check4['stock_actual']} KG")
    print(f"  [OK] Valoración restaurada a: ${inv_check4['costo_total']:.2f} USD")
    
    # Limpiar datos de prueba
    db = SessionLocal()
    db.delete(db.query(Salida).filter(Salida.id == sal_id).first())
    db.delete(db.query(Entrada).filter(Entrada.id == dir_id).first())
    db.delete(db.query(Entrada).filter(Entrada.id == ent_id).first())
    db.delete(db.query(Producto).filter(Producto.id == 9999).first())
    db.commit()
    db.close()
    print("  [OK] Datos de prueba limpiados correctamente.")
    
    # 12. Dashboard de KPIs (/api/dashboard/stats)
    print("\n11. Consultando Métricas Reales del Dashboard (/api/dashboard/stats)...")
    res_dash = client.get("/api/dashboard/stats", headers=headers)
    assert res_dash.status_code == 200
    dash = res_dash.json()
    print(f"  • Total Productos en Catálogo:    {dash['total_productos']}")
    print(f"  • Productos con Existencia:       {dash['productos_con_stock']}")
    print(f"  • Total Categorías:              {dash['total_categorias']}")
    print(f"  • Total Proveedores:             {dash['total_proveedores']}")
    print(f"  • Total Personal Autorizado:     {dash['total_personal_autorizado']}")
    print(f"  • Total Centros de Costo:        {dash['total_centros_costo']}")
    print(f"  • VALOR TOTAL INVENTARIO REAL:   ${dash['valor_total_inventario_usd']:,.2f} USD")
    print(f"  • Alertas de Stock Mínimo:       {dash['alertas_stock_minimo']}")
    
    print("\n==================================================")
    print("TODAS LAS PRUEBAS DE LÓGICA DEL BACKEND PASARON AL 100%") 
    print("==================================================")

if __name__ == "__main__":
    test_full_backend_logic()
