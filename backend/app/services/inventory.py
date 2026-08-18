from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy import func
from fastapi import HTTPException
from ..models import (
    Producto, Inventario, Entrada, DetalleEntrada, Salida, DetalleSalida,
    Proveedor, CentroCosto, PersonalAutorizado
)

def generar_correlativo_entrada(db: Session) -> str:
    now = datetime.utcnow()
    anio = now.year
    prefix = f"ENT-{anio}-"
    last = db.query(Entrada).filter(Entrada.numero_entrada.like(f"{prefix}%")).order_by(Entrada.id.desc()).first()
    if last and last.numero_entrada:
        try:
            num = int(last.numero_entrada.split("-")[-1]) + 1
        except ValueError:
            num = db.query(Entrada).count() + 1
    else:
        num = 1
    return f"{prefix}{num:04d}"

def generar_correlativo_salida(db: Session) -> str:
    now = datetime.utcnow()
    anio = now.year
    prefix = f"SAL-{anio}-"
    last = db.query(Salida).filter(Salida.numero_salida.like(f"{prefix}%")).order_by(Salida.id.desc()).first()
    if last and last.numero_salida:
        try:
            num = int(last.numero_salida.split("-")[-1]) + 1
        except ValueError:
            num = db.query(Salida).count() + 1
    else:
        num = 1
    return f"{prefix}{num:04d}"

def recalcular_pmp_producto(db: Session, id_producto: int):
    inv = db.query(Inventario).filter(Inventario.id_producto == id_producto).first()
    if not inv:
        inv = Inventario(id_producto=id_producto, stock_actual=0.0, costo_unitario_promedio=0.0, costo_total=0.0)
        db.add(inv)
        db.flush()
    
    # Obtener todas las entradas regulares de inventario activas ordenadas por fecha
    entradas = (
        db.query(DetalleEntrada)
        .join(Entrada)
        .filter(DetalleEntrada.id_producto == id_producto, Entrada.estado == "activo", Entrada.tipo_entrada == "inventario")
        .order_by(Entrada.fecha.asc(), Entrada.id.asc())
        .all()
    )
    
    # Obtener todas las salidas regulares de inventario activas ordenadas por fecha
    salidas = (
        db.query(DetalleSalida)
        .join(Salida)
        .filter(DetalleSalida.id_producto == id_producto, Salida.estado == "activo", Salida.tipo_salida == "inventario")
        .order_by(Salida.fecha.asc(), Salida.id.asc())
        .all()
    )
    
    # Combinar cronológicamente transacciones
    eventos = []
    for e in entradas:
        eventos.append({"tipo": "entrada", "fecha": e.entrada.fecha, "id": e.id, "obj": e, "cant": e.cantidad, "costo_tot": e.costo_total})
    for s in salidas:
        eventos.append({"tipo": "salida", "fecha": s.salida.fecha, "id": s.id, "obj": s, "cant": s.cantidad, "costo_tot": 0.0})
    
    eventos.sort(key=lambda x: (x["fecha"], x["tipo"] == "salida"))
    
    stock = 0.0
    cantidad_acumulada = 0.0
    costo_acumulado = 0.0
    pmp = 0.0
    quiebres = 0
    
    for ev in eventos:
        if ev["tipo"] == "entrada":
            stock += ev["cant"]
            cantidad_acumulada += ev["cant"]
            costo_acumulado += ev["costo_tot"]
            if cantidad_acumulada > 0:
                pmp = costo_acumulado / cantidad_acumulada
        elif ev["tipo"] == "salida":
            stock -= ev["cant"]
            ev["obj"].costo_unitario = round(pmp, 4)
            ev["obj"].costo_total = round(ev["cant"] * pmp, 4)
            if stock <= 0:
                quiebres += 1
                stock = 0.0
                cantidad_acumulada = 0.0
                costo_acumulado = 0.0
    
    inv.stock_actual = round(max(stock, 0.0), 4)
    inv.costo_unitario_promedio = round(pmp, 4)
    inv.costo_total = round(inv.stock_actual * inv.costo_unitario_promedio, 2)
    inv.contador_quiebres = quiebres
    inv.fecha_actualizacion = datetime.utcnow()
    db.commit()
    db.refresh(inv)
    return inv

def procesar_entrada(db: Session, entrada: Entrada, items_data: list, usuario_nombre: str = "Admin") -> Entrada:
    if not items_data:
        raise HTTPException(status_code=400, detail="La entrada debe incluir al menos un producto")
    
    entrada.numero_entrada = generar_correlativo_entrada(db)
    entrada.registrado_por = usuario_nombre
    entrada.estado = "activo"
    entrada.fecha = datetime.utcnow()
    db.add(entrada)
    db.flush()
    
    for item in items_data:
        prod = db.query(Producto).filter(Producto.id == item.id_producto).first()
        if not prod:
            raise HTTPException(status_code=404, detail=f"Producto {item.id_producto} no encontrado")
        if item.cantidad <= 0:
            raise HTTPException(status_code=400, detail="La cantidad debe ser mayor a 0")
        
        c_tot = item.costo_total
        c_unit = item.costo_unitario
        if c_tot is None or c_tot < 0:
            if c_unit is not None and c_unit >= 0:
                c_tot = round(item.cantidad * c_unit, 4)
            else:
                raise HTTPException(status_code=400, detail="Debe indicar el costo total o unitario del producto ingresado")
        c_unit = round(c_tot / item.cantidad, 4)
        
        det = DetalleEntrada(
            id_entrada=entrada.id,
            id_producto=item.id_producto,
            cantidad=item.cantidad,
            costo_unitario=c_unit,
            costo_total=c_tot,
            notas=item.notas
        )
        db.add(det)
    
    db.commit()
    db.refresh(entrada)
    
    # Solo recalcular inventario si es tipo "inventario"
    if entrada.tipo_entrada == "inventario":
        for item in entrada.detalles:
            recalcular_pmp_producto(db, item.id_producto)
    
    return entrada

def procesar_salida(db: Session, salida: Salida, items_data: list, usuario_nombre: str = "Admin") -> Salida:
    if not items_data:
        raise HTTPException(status_code=400, detail="La salida debe contener al menos un producto")
    
    salida.numero_salida = generar_correlativo_salida(db)
    salida.registrado_por = usuario_nombre
    salida.estado = "activo"
    salida.fecha = datetime.utcnow()
    db.add(salida)
    db.flush()
    
    for item in items_data:
        prod = db.query(Producto).filter(Producto.id == item.id_producto).first()
        if not prod:
            raise HTTPException(status_code=404, detail=f"Producto {item.id_producto} no encontrado")
        if prod.estado == "inactivo":
            raise HTTPException(status_code=400, detail=f"El producto '{prod.nombre}' está inactivo")
        if item.cantidad <= 0:
            raise HTTPException(status_code=400, detail="La cantidad de salida debe ser mayor a 0")
        
        inv = prod.inventario
        stock_disp = inv.stock_actual if inv else 0.0
        pmp_actual = inv.costo_unitario_promedio if inv else 0.0
        
        if salida.tipo_salida == "inventario":
            if stock_disp < item.cantidad:
                umb_nombre = prod.unidad_medida.abreviatura if prod.unidad_medida else "UND"
                raise HTTPException(
                    status_code=400,
                    detail=f"Stock insuficiente para '{prod.nombre}'. Disponible: {stock_disp} {umb_nombre}, Solicitado: {item.cantidad}"
                )
        
        det = DetalleSalida(
            id_salida=salida.id,
            id_producto=item.id_producto,
            cantidad=item.cantidad,
            costo_unitario=pmp_actual,
            costo_total=round(item.cantidad * pmp_actual, 4),
            notas=item.notas
        )
        db.add(det)
    
    db.commit()
    db.refresh(salida)
    
    if salida.tipo_salida == "inventario":
        for item in salida.detalles:
            recalcular_pmp_producto(db, item.id_producto)
    
    return salida

def anular_entrada(db: Session, id_entrada: int, motivo: str):
    ent = db.query(Entrada).filter(Entrada.id == id_entrada).first()
    if not ent:
        raise HTTPException(status_code=404, detail="Entrada no encontrada")
    if ent.estado == "anulado":
        raise HTTPException(status_code=400, detail="La entrada ya está anulada")
    ent.estado = "anulado"
    ent.motivo_anulacion = motivo
    db.commit()
    if ent.tipo_entrada == "inventario":
        for det in ent.detalles:
            recalcular_pmp_producto(db, det.id_producto)
    return ent

def anular_salida(db: Session, id_salida: int, motivo: str):
    sal = db.query(Salida).filter(Salida.id == id_salida).first()
    if not sal:
        raise HTTPException(status_code=404, detail="Salida no encontrada")
    if sal.estado == "anulado":
        raise HTTPException(status_code=400, detail="La salida ya está anulada")
    sal.estado = "anulado"
    sal.motivo_anulacion = motivo
    db.commit()
    if sal.tipo_salida == "inventario":
        for det in sal.detalles:
            recalcular_pmp_producto(db, det.id_producto)
    return sal
