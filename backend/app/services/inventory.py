from sqlalchemy.orm import Session
from fastapi import HTTPException
from ..models import Producto, Movimiento, DetalleMovimiento

def recalcular_pmp_producto(db: Session, id_producto: int):
    producto = db.query(Producto).filter(Producto.id == id_producto).first()
    if not producto:
        return
    detalles = (
        db.query(DetalleMovimiento)
        .join(Movimiento)
        .filter(DetalleMovimiento.id_producto == id_producto)
        .filter(Movimiento.estado == "activo")
        .order_by(Movimiento.fecha_registro.asc(), Movimiento.id.asc())
        .all()
    )
    stock = 0.0
    cantidad_acumulada = 0.0
    costo_acumulado = 0.0
    costo_promedio = 0.0
    quiebres = 0
    for item in detalles:
        t_mov = item.movimiento.tipo_movimiento
        cant = item.cantidad
        if t_mov in ["carga_inicial", "entrada"]:
            cantidad_acumulada += cant
            costo_acumulado += item.costo_total
            stock += cant
            if cantidad_acumulada > 0:
                costo_promedio = costo_acumulado / cantidad_acumulada
        elif t_mov == "salida":
            stock -= cant
            item.costo_unitario = costo_promedio
            item.costo_total = round(cant * costo_promedio, 4)
            if stock <= 0:
                quiebres += 1
                stock = 0.0
                cantidad_acumulada = 0.0
                costo_acumulado = 0.0
    producto.stock_actual = round(max(stock, 0.0), 4)
    producto.costo_unitario_promedio = round(costo_promedio, 4)
    producto.costo_total = round(producto.stock_actual * producto.costo_unitario_promedio, 2)
    producto.contador_quiebres = quiebres
    db.commit()
    db.refresh(producto)

def procesar_movimiento(db: Session, movimiento: Movimiento, nombre_usuario: str = "Admin"):
    for item in movimiento.detalles:
        producto = db.query(Producto).filter(Producto.id == item.id_producto).first()
        if not producto:
            raise HTTPException(status_code=404, detail=f"Producto {item.id_producto} no encontrado")
        if producto.estado == "inactivo":
            raise HTTPException(status_code=400, detail=f"El producto '{producto.nombre}' está inactivo")
        if movimiento.tipo_movimiento in ["carga_inicial", "entrada"]:
            if item.cantidad <= 0:
                raise HTTPException(status_code=400, detail="La cantidad debe ser mayor a 0")
            if item.costo_total is None or item.costo_total < 0:
                if item.costo_unitario is not None and item.costo_unitario >= 0:
                    item.costo_total = round(item.cantidad * item.costo_unitario, 4)
                else:
                    raise HTTPException(status_code=400, detail="Debe indicar el costo total o unitario")
            item.costo_unitario = round(item.costo_total / item.cantidad, 4)
        elif movimiento.tipo_movimiento == "salida":
            if item.cantidad <= 0:
                raise HTTPException(status_code=400, detail="La cantidad de salida debe ser mayor a 0")
            if producto.stock_actual < item.cantidad:
                raise HTTPException(
                    status_code=400,
                    detail=f"Stock insuficiente para '{producto.nombre}'. Disponible: {producto.stock_actual} {producto.unidad_medida}, Solicitado: {item.cantidad}"
                )
            item.costo_unitario = producto.costo_unitario_promedio
            item.costo_total = round(item.cantidad * producto.costo_unitario_promedio, 4)
    db.add(movimiento)
    db.commit()
    db.refresh(movimiento)
    for item in movimiento.detalles:
        recalcular_pmp_producto(db, item.id_producto)
    return movimiento

def anular_movimiento(db: Session, id_movimiento: int, motivo_anulacion: str):
    movimiento = db.query(Movimiento).filter(Movimiento.id == id_movimiento).first()
    if not movimiento:
        raise HTTPException(status_code=404, detail="Movimiento no encontrado")
    if movimiento.estado == "anulado":
        raise HTTPException(status_code=400, detail="El movimiento ya se encuentra anulado")
    movimiento.estado = "anulado"
    movimiento.motivo_anulacion = motivo_anulacion
    db.commit()
    for item in movimiento.detalles:
        recalcular_pmp_producto(db, item.id_producto)
    return movimiento
