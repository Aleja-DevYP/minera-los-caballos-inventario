import os
import sys
from datetime import datetime
import openpyxl

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import engine, Base, SessionLocal
from app.models import Producto, Movimiento, DetalleMovimiento, Usuario
from app.services.inventory import recalcular_pmp_producto

EXCEL_PATH = r"C:\Users\USUARIO\Downloads\Plantilla-Inventario-MINERA LOS CABALLOS.xlsm"

def migrar_desde_excel():
    if not os.path.exists(EXCEL_PATH):
        print(f"Error: No se encontró el archivo Excel en {EXCEL_PATH}")
        return

    print("==================================================")
    print("MIGRACION DE DATOS DE EXCEL A BASE DE DATOS")
    print("Plantilla: Plantilla-Inventario-MINERA LOS CABALLOS.xlsm")
    print("==================================================")
    
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    try:
        wb = openpyxl.load_workbook(EXCEL_PATH, data_only=True)
        
        # 1. Migrar PRODUCTOS
        sheet_prod = wb["PRODUCTOS"]
        prod_count = 0
        for r in range(8, sheet_prod.max_row + 1):
            pid = sheet_prod.cell(row=r, column=2).value
            pname = sheet_prod.cell(row=r, column=3).value
            umb = sheet_prod.cell(row=r, column=4).value
            desc = sheet_prod.cell(row=r, column=5).value
            status = sheet_prod.cell(row=r, column=6).value
            min_stk = sheet_prod.cell(row=r, column=7).value
            quiebre = sheet_prod.cell(row=r, column=8).value
            
            if pid is not None and pname is not None:
                try:
                    pid_int = int(pid)
                except ValueError:
                    continue
                
                existente = db.query(Producto).filter(Producto.id == pid_int).first()
                if not existente:
                    prod = Producto(
                        id=pid_int,
                        nombre=str(pname).strip().upper(),
                        categoria=str(desc).strip().upper() if desc else "GENERAL",
                        unidad_medida=str(umb).strip().upper() if umb else "UNIDAD",
                        stock_minimo=float(min_stk) if min_stk is not None else 0.0,
                        stock_actual=0.0,
                        costo_unitario_promedio=0.0,
                        costo_total=0.0,
                        estado=str(status).strip().lower() if status else "activo",
                        contador_quiebres=int(quiebre) if quiebre is not None and str(quiebre).isdigit() else 0
                    )
                    db.add(prod)
                    prod_count += 1
        
        db.commit()
        print(f"[OK] {prod_count} productos importados al catálogo maestro.")
        
        # 2. Migrar CARGA INICIAL
        sheet_ci = wb["CARGA INICIAL"]
        ci_count = 0
        for r in range(8, sheet_ci.max_row + 1):
            pid = sheet_ci.cell(row=r, column=2).value
            qty = sheet_ci.cell(row=r, column=5).value
            cost = sheet_ci.cell(row=r, column=6).value
            date_val = sheet_ci.cell(row=r, column=7).value
            
            if pid is not None and qty is not None:
                try:
                    pid_int = int(pid)
                    qty_flt = float(qty)
                    cost_flt = float(str(cost).replace(",", ".")) if cost is not None else 0.0
                except (ValueError, TypeError):
                    continue
                
                if qty_flt > 0:
                    dt = datetime.utcnow()
                    if isinstance(date_val, datetime):
                        dt = date_val
                    
                    mov = Movimiento(
                        tipo_movimiento="carga_inicial",
                        centro_costo="Inventario Inicial",
                        registrado_por="Carga Inicial Excel",
                        estado="activo",
                        notas="Apertura de saldo inicial desde plantilla Excel",
                        fecha_registro=dt
                    )
                    db.add(mov)
                    db.flush()
                    
                    item = DetalleMovimiento(
                        id_movimiento=mov.id,
                        id_producto=pid_int,
                        cantidad=qty_flt,
                        costo_unitario=round(cost_flt / qty_flt, 4) if qty_flt > 0 else 0.0,
                        costo_total=cost_flt
                    )
                    db.add(item)
                    ci_count += 1
        
        db.commit()
        print(f"[OK] {ci_count} registros de carga inicial procesados.")
        
        # 3. Migrar MOVIMIENTOS
        sheet_mov = wb["MOVIMIENTOS"]
        mov_count = 0
        rows_to_process = []
        for r in range(7, sheet_mov.max_row + 1):
            mid = sheet_mov.cell(row=r, column=2).value
            mtype = sheet_mov.cell(row=r, column=3).value
            pid = sheet_mov.cell(row=r, column=4).value
            qty = sheet_mov.cell(row=r, column=6).value
            cost = sheet_mov.cell(row=r, column=8).value
            date_val = sheet_mov.cell(row=r, column=9).value
            area = sheet_mov.cell(row=r, column=10).value
            status = sheet_mov.cell(row=r, column=13).value
            motivo = sheet_mov.cell(row=r, column=14).value
            
            if mid is not None and pid is not None and qty is not None:
                try:
                    pid_int = int(pid)
                    qty_flt = abs(float(qty))
                    cost_flt = float(str(cost).replace(",", ".")) if cost is not None else 0.0
                    mid_int = int(mid)
                except (ValueError, TypeError):
                    continue
                
                dt = datetime.utcnow()
                if isinstance(date_val, datetime):
                    dt = date_val
                
                rows_to_process.append({
                    "row": r,
                    "mid": mid_int,
                    "mtype": str(mtype).strip().lower() if mtype else "salida",
                    "pid": pid_int,
                    "qty": qty_flt,
                    "cost": cost_flt,
                    "date": dt,
                    "area": str(area).strip() if area else "General",
                    "status": "anulado" if str(status).strip().lower() == "anulado" else "activo",
                    "motivo": str(motivo).strip() if motivo else None
                })
        
        rows_to_process.sort(key=lambda x: x["date"])
        
        for item_data in rows_to_process:
            mov = Movimiento(
                numero_movimiento=item_data["mid"],
                tipo_movimiento=item_data["mtype"],
                centro_costo=item_data["area"],
                registrado_por="Histórico Excel",
                estado=item_data["status"],
                motivo_anulacion=item_data["motivo"],
                fecha_registro=item_data["date"]
            )
            db.add(mov)
            db.flush()
            
            unit_c = round(item_data["cost"] / item_data["qty"], 4) if item_data["mtype"] == "entrada" and item_data["qty"] > 0 else item_data["cost"]
            tot_c = item_data["cost"] if item_data["mtype"] == "entrada" else round(item_data["qty"] * unit_c, 4)
            
            item = DetalleMovimiento(
                id_movimiento=mov.id,
                id_producto=item_data["pid"],
                cantidad=item_data["qty"],
                costo_unitario=unit_c,
                costo_total=tot_c
            )
            db.add(item)
            mov_count += 1
        
        db.commit()
        print(f"[OK] {mov_count} movimientos históricos registrados.")
        
        # 4. Recalcular PMP y existencias
        print("\nRecalculando Costo Medio Ponderado (PMP) y existencias...")
        all_products = db.query(Producto).all()
        for p in all_products:
            recalcular_pmp_producto(db, p.id)
        
        total_valor = sum(p.costo_total for p in db.query(Producto).filter(Producto.estado == "activo").all())
        con_stock = db.query(Producto).filter(Producto.stock_actual > 0, Producto.estado == "activo").count()
        print("==================================================")
        print("RESULTADOS DE LA MIGRACION:")
        print(f"  • Total productos en base de datos: {len(all_products)}")
        print(f"  • Productos activos con stock: {con_stock}")
        print(f"  • Valor Total Inventario Calculado: ${total_valor:,.2f} USD")
        print("==================================================")
        print("Migración completada exitosamente.")
    
    finally:
        db.close()

if __name__ == "__main__":
    migrar_desde_excel()
