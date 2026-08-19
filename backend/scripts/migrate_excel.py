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

def migrar_excel_completo():
    if not os.path.exists(EXCEL_PATH):
        print(f"Error: No se encontró el archivo Excel en {EXCEL_PATH}")
        return

    print("=================================================================")
    print("FASE 3: MIGRACION DE DATOS EXCEL A BASE DE DATOS")
    print("Plantilla: Plantilla-Inventario-MINERA LOS CABALLOS.xlsm")
    print("=================================================================")
    
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    
    try:
        wb = openpyxl.load_workbook(EXCEL_PATH, data_only=True)

        # 0. Asegurar categorías y unidades maestras por defecto
        default_cats = [
            ("INSUMOS PRODUCTIVOS", "Químicos, reactivos y agentes de beneficio minero"),
            ("EQUIPOS DE PROTECCION PERSONAL", "EPP y seguridad industrial"),
            ("REPUESTOS MECANICOS", "Rodamientos, bandas, correas, válvulas y repuestos"),
            ("COMBUSTIBLES Y LUBRICANTES", "Gasoil, lubricantes, grasas y aceites"),
            ("HERRAMIENTAS Y FERRETERIA", "Discos de corte, electrodos, tornillería y ferretería"),
            ("MATERIALES ELECTRICOS", "Cables, breakers, contactores e iluminación"),
            ("LABORATORIO Y ENSAYE", "Crisoles, copelas, fundentes e insumos de ensaye")
        ]
        for cname, cdesc in default_cats:
            if not db.query(Categoria).filter(Categoria.nombre == cname).first():
                db.add(Categoria(nombre=cname, descripcion=cdesc, activo=True))

        default_umbs = [
            ("KILOGRAMO", "KG"),
            ("LITRO", "LTS"),
            ("UNIDAD", "UND"),
            ("METRO", "MTS"),
            ("PAR", "PAR"),
            ("SACO", "SC"),
            ("TAMBOR", "TMB"),
            ("PAQUETE", "PQT"),
            ("ROLLO", "RLL"),
            ("CAJA", "CJ")
        ]
        for uname, uabrv in default_umbs:
            if not db.query(UnidadMedida).filter(UnidadMedida.abreviatura == uabrv).first():
                db.add(UnidadMedida(nombre=uname, abreviatura=uabrv, activo=True))

        # Centros de Costo por defecto
        default_ccs = [
            ("PLANTA CLEIBERT", "Planta Principal de Procesamiento"),
            ("JUMBO 325", "Frente de Perforación Mecanizada"),
            ("MINA SUBTERRÁNEA", "Nivel -50 Galería Central"),
            ("SERVICIOS GENERALES", "Mantenimiento, Taller y Campamento"),
            ("LABORATORIO QUÍMICO", "Análisis Metalúrgico y Ensayos")
        ]
        cc_map = {}
        for ccname, ccdesc in default_ccs:
            cc = db.query(CentroCosto).filter(CentroCosto.nombre == ccname).first()
            if not cc:
                cc = CentroCosto(nombre=ccname, descripcion=ccdesc, activo=True)
                db.add(cc)
                db.flush()
            cc_map[ccname] = cc.id
        db.commit()

        # Personal Autorizado por defecto
        default_pers = [
            ("V-14555666", "GUERRA", "SUPERVISOR DE GUARDIA", cc_map.get("PLANTA CLEIBERT")),
            ("V-18999888", "CLEIBERT", "OPERADOR DE PLANTA", cc_map.get("PLANTA CLEIBERT")),
            ("V-20111222", "JOSE BRITO", "JEFE DE ALMACEN", cc_map.get("SERVICIOS GENERALES")),
            ("V-22333444", "CARLOS ZORRILLA", "ADMINISTRADOR GENERAL", cc_map.get("SERVICIOS GENERALES"))
        ]
        for ced, nom, carg, idcc in default_pers:
            if not db.query(PersonalAutorizado).filter(PersonalAutorizado.cedula == ced).first():
                db.add(PersonalAutorizado(cedula=ced, nombre_completo=nom, cargo=carg, id_centro_costo=idcc, activo=True))
        db.commit()

        # Cache de Tablas Maestras
        cats_cache = {c.nombre.upper(): c.id for c in db.query(Categoria).all()}
        umbs_cache = {u.abreviatura.upper(): u.id for u in db.query(UnidadMedida).all()}
        umbs_name_cache = {u.nombre.upper(): u.id for u in db.query(UnidadMedida).all()}
        ccs_cache = {c.nombre.upper(): c.id for c in db.query(CentroCosto).all()}
        pers_cache = {p.nombre_completo.upper(): p.id for p in db.query(PersonalAutorizado).all()}
        
        # 1. Mapeo de Categorías de Minera Los Caballos
        def resolver_categoria(cat_raw):
            if not cat_raw:
                return cats_cache.get("INSUMOS PRODUCTIVOS", 1)
            c_norm = str(cat_raw).strip().upper()
            if c_norm in cats_cache:
                return cats_cache[c_norm]
            # Clasificación inteligente si no existe exacta
            if any(k in c_norm for k in ["QUIMICO", "REACTIVO", "CIANURO", "CAL", "ACIDO", "BORAX", "LIXIV"]):
                return cats_cache.get("INSUMOS PRODUCTIVOS", 1)
            elif any(k in c_norm for k in ["EPP", "SEGURIDAD", "GUANTE", "MASCAR", "PROTECT", "LENTE"]):
                return cats_cache.get("EQUIPOS DE PROTECCION PERSONAL", 2)
            elif any(k in c_norm for k in ["REPUESTO", "MECANIC", "RODAM", "CORREA", "BANDA", "VALV"]):
                return cats_cache.get("REPUESTOS MECANICOS", 3)
            elif any(k in c_norm for k in ["COMBUST", "GASOIL", "DIESEL", "LUBRIC", "ACEITE", "GRASA"]):
                return cats_cache.get("COMBUSTIBLES Y LUBRICANTES", 4)
            elif any(k in c_norm for k in ["HERRAM", "DISCO", "ELECTROD", "TORNILL", "CADENA"]):
                return cats_cache.get("HERRAMIENTAS Y FERRETERIA", 5)
            elif any(k in c_norm for k in ["LABORAT", "ENSAYE", "CRISOL", "COPELA"]):
                return cats_cache.get("LABORATORIO Y ENSAYE", 7)
            else:
                # Crear nueva si es una categoría válida nueva
                new_c = Categoria(nombre=c_norm, descripcion=f"Categoría {c_norm} migrada de Excel", activo=True)
                db.add(new_c)
                db.flush()
                cats_cache[c_norm] = new_c.id
                return new_c.id
        
        # 2. Mapeo de Unidades de Medida
        def resolver_umb(umb_raw):
            if not umb_raw:
                return umbs_cache.get("UND", 3)
            u_norm = str(umb_raw).strip().upper()
            if u_norm in umbs_cache:
                return umbs_cache[u_norm]
            if u_norm in umbs_name_cache:
                return umbs_name_cache[u_norm]
            # Abreviaciones comunes del Excel
            map_abrv = {
                "KILOGRAMOS": "KG", "KILOGRAMO": "KG", "KGS": "KG", "KG": "KG",
                "LITROS": "LTS", "LITRO": "LTS", "LTS": "LTS", "LT": "LTS",
                "UNIDADES": "UND", "UNIDAD": "UND", "UND": "UND", "UNID": "UND", "PZA": "UND", "PIEZA": "UND",
                "METROS": "MTS", "METRO": "MTS", "MTS": "MTS", "M": "MTS",
                "PARES": "PAR", "PAR": "PAR",
                "SACOS": "SC", "SACO": "SC", "BULTOS": "SC", "BULTO": "SC",
                "TAMBORES": "TMB", "TAMBOR": "TMB", "CILINDROS": "TMB", "CILINDRO": "TMB",
                "PAQUETES": "PQT", "PAQUETE": "PQT",
                "ROLLOS": "RLL", "ROLLO": "RLL",
                "CAJAS": "CJ", "CAJA": "CJ"
            }
            abrv = map_abrv.get(u_norm, u_norm[:10])
            if abrv in umbs_cache:
                return umbs_cache[abrv]
            new_u = UnidadMedida(nombre=u_norm, abreviatura=abrv, activo=True)
            db.add(new_u)
            db.flush()
            umbs_cache[abrv] = new_u.id
            return new_u.id
        
        # -------------------------------------------------------------
        # PASO 1: MIGRAR PRODUCTOS (Hoja PRODUCTOS)
        # -------------------------------------------------------------
        print("\n[Paso 1/4] Migrando Catálogo Maestro de Productos...")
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
            
            if pid is not None and pname is not None and str(pname).strip():
                try:
                    pid_int = int(pid)
                except ValueError:
                    continue
                
                cat_id = resolver_categoria(desc)
                umb_id = resolver_umb(umb)
                
                prod = db.query(Producto).filter(Producto.id == pid_int).first()
                if not prod:
                    prod = Producto(
                        id=pid_int,
                        nombre=str(pname).strip().upper(),
                        id_categoria=cat_id,
                        id_unidad_medida=umb_id,
                        descripcion=str(desc).strip() if desc else None,
                        estado=str(status).strip().lower() if status else "activo"
                    )
                    db.add(prod)
                    db.flush()
                else:
                    prod.nombre = str(pname).strip().upper()
                    prod.id_categoria = cat_id
                    prod.id_unidad_medida = umb_id
                    prod.descripcion = str(desc).strip() if desc else None
                    prod.estado = str(status).strip().lower() if status else "activo"
                
                inv = db.query(Inventario).filter(Inventario.id_producto == pid_int).first()
                if not inv:
                    inv = Inventario(
                        id_producto=pid_int,
                        stock_minimo=float(min_stk) if min_stk is not None else 0.0,
                        stock_actual=0.0,
                        costo_unitario_promedio=0.0,
                        costo_total=0.0,
                        contador_quiebres=int(quiebre) if quiebre is not None and str(quiebre).isdigit() else 0
                    )
                    db.add(inv)
                else:
                    inv.stock_minimo = float(min_stk) if min_stk is not None else 0.0
                    inv.contador_quiebres = int(quiebre) if quiebre is not None and str(quiebre).isdigit() else 0
                
                prod_count += 1
        
        db.commit()
        print(f"  [OK] {prod_count} productos cargados y estructurados con éxito.")
        
        # -------------------------------------------------------------
        # PASO 2: MIGRAR CARGA INICIAL (Hoja CARGA INICIAL)
        # -------------------------------------------------------------
        print("\n[Paso 2/4] Migrando Saldos de Apertura (Carga Inicial)...")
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
                    dt = datetime(2026, 1, 1, 8, 0, 0)
                    if isinstance(date_val, datetime):
                        dt = date_val
                    
                    num_ent = f"INI-{pid_int:04d}"
                    existente_ent = db.query(Entrada).filter(Entrada.numero_entrada == num_ent).first()
                    if not existente_ent:
                        ent = Entrada(
                            numero_entrada=num_ent,
                            fecha=dt,
                            numero_nota_entrega="SALDO-INICIAL-EXCEL",
                            tipo_entrada="inventario",
                            registrado_por="Carga Inicial Excel",
                            estado="activo",
                            observaciones="Saldo inicial de inventario apertura"
                        )
                        db.add(ent)
                        db.flush()
                        
                        det = DetalleEntrada(
                            id_entrada=ent.id,
                            id_producto=pid_int,
                            cantidad=qty_flt,
                            costo_unitario=round(cost_flt / qty_flt, 4) if qty_flt > 0 else 0.0,
                            costo_total=cost_flt,
                            notas="Inventario Físico de Apertura"
                        )
                        db.add(det)
                        ci_count += 1
        
        db.commit()
        print(f"  [OK] {ci_count} saldos iniciales ingresados como vales de apertura.")
        
        # -------------------------------------------------------------
        # PASO 3: MIGRAR MOVIMIENTOS HISTORICOS (Hoja MOVIMIENTOS)
        # -------------------------------------------------------------
        print("\n[Paso 3/4] Migrando Movimientos Históricos (Entradas y Salidas)...")
        sheet_mov = wb["MOVIMIENTOS"]
        mov_rows = []
        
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
                
                mov_rows.append({
                    "mid": mid_int,
                    "type": str(mtype).strip().lower() if mtype else "salida",
                    "pid": pid_int,
                    "qty": qty_flt,
                    "cost": cost_flt,
                    "date": dt,
                    "area": str(area).strip() if area else "Planta Cleibert",
                    "status": "anulado" if str(status).strip().lower() == "anulado" else "activo",
                    "motivo": str(motivo).strip() if motivo else None
                })
        
        mov_rows.sort(key=lambda x: x["date"])
        ent_count, sal_count = 0, 0
        
        for m in mov_rows:
            if m["type"] == "entrada":
                num_ent = f"ENT-HIST-{m['mid']:04d}"
                if not db.query(Entrada).filter(Entrada.numero_entrada == num_ent).first():
                    ent = Entrada(
                        numero_entrada=num_ent,
                        fecha=m["date"],
                        numero_nota_entrega=f"FAC-EXCEL-{m['mid']}",
                        tipo_entrada="inventario",
                        registrado_por="Histórico Excel",
                        estado=m["status"],
                        motivo_anulacion=m["motivo"],
                        observaciones="Movimiento de compra migrado de Excel"
                    )
                    db.add(ent)
                    db.flush()
                    
                    u_cost = round(m["cost"] / m["qty"], 4) if m["qty"] > 0 else 0.0
                    det = DetalleEntrada(
                        id_entrada=ent.id,
                        id_producto=m["pid"],
                        cantidad=m["qty"],
                        costo_unitario=u_cost,
                        costo_total=m["cost"]
                    )
                    db.add(det)
                    ent_count += 1
            
            elif m["type"] == "salida":
                num_sal = f"SAL-HIST-{m['mid']:04d}"
                if not db.query(Salida).filter(Salida.numero_salida == num_sal).first():
                    # Resolver Centro de Costo
                    area_norm = m["area"].upper()
                    cc_id = ccs_cache.get(area_norm)
                    if not cc_id:
                        new_cc = CentroCosto(nombre=m["area"], descripcion=f"Área {m['area']} migrada", activo=True)
                        db.add(new_cc)
                        db.flush()
                        ccs_cache[area_norm] = new_cc.id
                        cc_id = new_cc.id
                    
                    # Personal por defecto asignado al área
                    pers = db.query(PersonalAutorizado).filter(PersonalAutorizado.id_centro_costo == cc_id).first()
                    if not pers:
                        pers = db.query(PersonalAutorizado).first()
                    pers_id = pers.id if pers else 1
                    
                    sal = Salida(
                        numero_salida=num_sal,
                        fecha=m["date"],
                        id_centro_costo=cc_id,
                        id_personal_autorizado=pers_id,
                        tipo_salida="inventario",
                        registrado_por="Histórico Excel",
                        estado=m["status"],
                        motivo_anulacion=m["motivo"],
                        observaciones=f"Despacho histórico a {m['area']}"
                    )
                    db.add(sal)
                    db.flush()
                    
                    det = DetalleSalida(
                        id_salida=sal.id,
                        id_producto=m["pid"],
                        cantidad=m["qty"],
                        costo_unitario=m["cost"], # Costo registrado en el momento
                        costo_total=round(m["qty"] * m["cost"], 4)
                    )
                    db.add(det)
                    sal_count += 1
        
        db.commit()
        print(f"  [OK] {ent_count} entradas y {sal_count} salidas históricas procesadas.")
        
        # -------------------------------------------------------------
        # PASO 4: RECALCULAR PMP Y EXISTENCIAS EN TIEMPO REAL
        # -------------------------------------------------------------
        print("\n[Paso 4/4] Recalculando Precio Medio Ponderado (PMP) y Saldos...")
        all_products = db.query(Producto).all()
        for p in all_products:
            recalcular_pmp_producto(db, p.id)
        
        tot_val = sum(i.costo_total for i in db.query(Inventario).all())
        con_stk = db.query(Inventario).filter(Inventario.stock_actual > 0).count()
        quiebres_tot = sum(i.contador_quiebres for i in db.query(Inventario).all())
        stk_bajo_tot = db.query(Inventario).filter(Inventario.stock_actual <= Inventario.stock_minimo).count()
        
        # Top 5 productos más valiosos
        top_5 = (
            db.query(Producto.nombre, Inventario.stock_actual, UnidadMedida.abreviatura, Inventario.costo_unitario_promedio, Inventario.costo_total)
            .join(Inventario, Producto.id == Inventario.id_producto)
            .join(UnidadMedida, Producto.id_unidad_medida == UnidadMedida.id)
            .order_by(Inventario.costo_total.desc())
            .limit(5)
            .all()
        )
        
        print("\n=================================================================")
        print("REPORTE DE AUDITORIA Y CIERRE DE MIGRACION (FASE 3):")
        print("=================================================================")
        print(f"  • Total Productos en Catálogo:     {len(all_products)}")
        print(f"  • Productos con Existencia Física: {con_stk}")
        print(f"  • Alertas de Stock Mínimo:         {stk_bajo_tot}")
        print(f"  • Total Quiebres Históricos:       {quiebres_tot}")
        print(f"  • VALORACION TOTAL INVENTARIO:     ${tot_val:,.2f} USD")
        print("=================================================================")
        print("\nTOP 5 PRODUCTOS DE MAYOR VALOR EN ALMACEN:")
        for idx, (nom, st, um, cu, ct) in enumerate(top_5, 1):
            print(f"  {idx}. {nom:<32} | Stock: {st:>8.2f} {um:<4} | PMP: ${cu:>7.2f} | Total: ${ct:>10,.2f} USD")
        print("=================================================================")
        print("MIGRACION COMPLETADA CON EXITO AL 100%")
        
    finally:
        db.close()

if __name__ == "__main__":
    migrar_excel_completo()
