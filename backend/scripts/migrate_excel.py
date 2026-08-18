import os
import sys
from datetime import datetime
import openpyxl

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import engine, Base, SessionLocal
from app.models import (
    Producto, Inventario, Categoria, UnidadMedida, Proveedor, CentroCosto, PersonalAutorizado,
    Entrada, DetalleEntrada, Salida, DetalleSalida
)
from app.services.inventory import recalcular_pmp_producto

EXCEL_PATH = r"C:\Users\USUARIO\Downloads\Plantilla-Inventario-MINERA LOS CABALLOS.xlsm"

def migrar_desde_excel():
    if not os.path.exists(EXCEL_PATH):
        print(f"Error: No se encontró el archivo Excel en {EXCEL_PATH}")
        return

    print("==================================================")
    print("MIGRACION DE DATOS EXCEL A MODELO DE 11 TABLAS")
    print("==================================================")
    
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    
    try:
        wb = openpyxl.load_workbook(EXCEL_PATH, data_only=True)
        
        # Cache de Categorías y Unidades de Medida
        cats_cache = {c.nombre: c.id for c in db.query(Categoria).all()}
        umbs_cache = {u.abreviatura: u.id for u in db.query(UnidadMedida).all()}
        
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
                
                cat_name = str(desc).strip().upper() if desc else "INSUMOS PRODUCTIVOS"
                if cat_name not in cats_cache:
                    new_cat = Categoria(nombre=cat_name, activo=True)
                    db.add(new_cat)
                    db.flush()
                    cats_cache[cat_name] = new_cat.id
                
                umb_name = str(umb).strip().upper() if umb else "UND"
                if umb_name not in umbs_cache:
                    new_umb = UnidadMedida(nombre=umb_name, abreviatura=umb_name[:10], activo=True)
                    db.add(new_umb)
                    db.flush()
                    umbs_cache[umb_name] = new_umb.id
                
                existente = db.query(Producto).filter(Producto.id == pid_int).first()
                if not existente:
                    prod = Producto(
                        id=pid_int,
                        nombre=str(pname).strip().upper(),
                        id_categoria=cats_cache[cat_name],
                        id_unidad_medida=umbs_cache[umb_name],
                        descripcion=str(desc).strip() if desc else None,
                        estado=str(status).strip().lower() if status else "activo"
                    )
                    db.add(prod)
                    db.flush()
                    
                    inv = Inventario(
                        id_producto=pid_int,
                        stock_minimo=float(min_stk) if min_stk is not None else 0.0,
                        stock_actual=0.0,
                        costo_unitario_promedio=0.0,
                        costo_total=0.0,
                        contador_quiebres=int(quiebre) if quiebre is not None and str(quiebre).isdigit() else 0
                    )
                    db.add(inv)
                    prod_count += 1
        
        db.commit()
        print(f"[OK] {prod_count} productos cargados con sus registros de inventario.")
        
        # 2. Migrar CARGA INICIAL (Entrada de saldo de apertura)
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
                    
                    ent = Entrada(
                        numero_entrada=f"INI-{pid_int:04d}",
                        fecha=dt,
                        numero_nota_entrega="APERTURA-EXCEL",
                        tipo_entrada="inventario",
                        registrado_por="Carga Inicial Excel",
                        estado="activo",
                        observaciones="Apertura de saldo inicial de inventario"
                    )
                    db.add(ent)
                    db.flush()
                    
                    det = DetalleEntrada(
                        id_entrada=ent.id,
                        id_producto=pid_int,
                        cantidad=qty_flt,
                        costo_unitario=round(cost_flt / qty_flt, 4) if qty_flt > 0 else 0.0,
                        costo_total=cost_flt
                    )
                    db.add(det)
                    ci_count += 1
        
        db.commit()
        print(f"[OK] {ci_count} saldos iniciales procesados.")
        
        # 3. Recalcular PMP
        print("\nRecalculando Costo Medio Ponderado (PMP)...")
        for p in db.query(Producto).all():
            recalcular_pmp_producto(db, p.id)
        
        tot_val = sum(i.costo_total for i in db.query(Inventario).all())
        con_stk = db.query(Inventario).filter(Inventario.stock_actual > 0).count()
        print("==================================================")
        print(f"MIGRACION EXITOSA:")
        print(f"  • Productos en Catálogo: {db.query(Producto).count()}")
        print(f"  • Productos con Stock Físico: {con_stk}")
        print(f"  • Valoración Total Inventario: ${tot_val:,.2f} USD")
        print("==================================================")
    
    finally:
        db.close()

if __name__ == "__main__":
    migrar_desde_excel()
