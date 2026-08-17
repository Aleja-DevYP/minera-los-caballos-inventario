from sqlalchemy.orm import Session
from fastapi import HTTPException
from ..models import Product, Movement, MovementItem

def recalculate_product_pmp(db: Session, product_id: int):
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        return
    items = (
        db.query(MovementItem)
        .join(Movement)
        .filter(MovementItem.product_id == product_id)
        .filter(Movement.status == "activo")
        .order_by(Movement.created_at.asc(), Movement.id.asc())
        .all()
    )
    stock = 0.0
    accumulated_qty = 0.0
    accumulated_cost = 0.0
    avg_cost = 0.0
    stockouts = 0
    for item in items:
        m_type = item.movement.movement_type
        qty = item.quantity
        if m_type in ["carga_inicial", "entrada"]:
            accumulated_qty += qty
            accumulated_cost += item.total_cost
            stock += qty
            if accumulated_qty > 0:
                avg_cost = accumulated_cost / accumulated_qty
        elif m_type == "salida":
            stock -= qty
            item.unit_cost = avg_cost
            item.total_cost = round(qty * avg_cost, 4)
            if stock <= 0:
                stockouts += 1
                stock = 0.0
                accumulated_qty = 0.0
                accumulated_cost = 0.0
    product.current_stock = round(max(stock, 0.0), 4)
    product.avg_unit_cost = round(avg_cost, 4)
    product.total_cost = round(product.current_stock * product.avg_unit_cost, 2)
    product.stockout_count = stockouts
    db.commit()
    db.refresh(product)

def process_movement(db: Session, movement: Movement, user_name: str = "Admin"):
    for item in movement.items:
        product = db.query(Product).filter(Product.id == item.product_id).first()
        if not product:
            raise HTTPException(status_code=404, detail=f"Producto {item.product_id} no encontrado")
        if product.status == "inactivo":
            raise HTTPException(status_code=400, detail=f"El producto '{product.name}' está inactivo")
        if movement.movement_type in ["carga_inicial", "entrada"]:
            if item.quantity <= 0:
                raise HTTPException(status_code=400, detail="La cantidad debe ser mayor a 0")
            if item.total_cost is None or item.total_cost < 0:
                if item.unit_cost is not None and item.unit_cost >= 0:
                    item.total_cost = round(item.quantity * item.unit_cost, 4)
                else:
                    raise HTTPException(status_code=400, detail="Indique el costo total o unitario")
            item.unit_cost = round(item.total_cost / item.quantity, 4)
        elif movement.movement_type == "salida":
            if item.quantity <= 0:
                raise HTTPException(status_code=400, detail="La cantidad de salida debe ser mayor a 0")
            if product.current_stock < item.quantity:
                raise HTTPException(
                    status_code=400,
                    detail=f"Stock insuficiente para '{product.name}'. Disponible: {product.current_stock} {product.unit_of_measure}, Solicitado: {item.quantity}"
                )
            item.unit_cost = product.avg_unit_cost
            item.total_cost = round(item.quantity * product.avg_unit_cost, 4)
    db.add(movement)
    db.commit()
    db.refresh(movement)
    for item in movement.items:
        recalculate_product_pmp(db, item.product_id)
    return movement

def void_movement(db: Session, movement_id: int, cancel_reason: str):
    movement = db.query(Movement).filter(Movement.id == movement_id).first()
    if not movement:
        raise HTTPException(status_code=404, detail="Movimiento no encontrado")
    if movement.status == "anulado":
        raise HTTPException(status_code=400, detail="El movimiento ya está anulado")
    movement.status = "anulado"
    movement.cancel_reason = cancel_reason
    db.commit()
    for item in movement.items:
        recalculate_product_pmp(db, item.product_id)
    return movement
