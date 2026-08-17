from typing import List, Optional
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from ..database import get_db
from ..models import Movement, MovementItem, User
from ..schemas import MovementCreate, MovementResponse, MovementVoid
from ..services.inventory import process_movement, void_movement
from ..auth import get_current_user, require_role

router = APIRouter(prefix="/api/movements", tags=["Movimientos y Vales de Almacén"])

@router.get("", response_model=List[MovementResponse])
def get_movements(
    movement_type: Optional[str] = None,
    status: Optional[str] = None,
    product_id: Optional[int] = None,
    cost_center: Optional[str] = None,
    limit: int = Query(100, le=500),
    db: Session = Depends(get_db)
):
    query = db.query(Movement)
    if movement_type:
        query = query.filter(Movement.movement_type == movement_type)
    if status:
        query = query.filter(Movement.status == status)
    if cost_center:
        query = query.filter(Movement.cost_center == cost_center)
    if product_id:
        query = query.join(MovementItem).filter(MovementItem.product_id == product_id)
    movements = query.order_by(Movement.created_at.desc(), Movement.id.desc()).limit(limit).all()
    for m in movements:
        for item in m.items:
            if item.product:
                item.product_name = item.product.name
                item.unit_of_measure = item.product.unit_of_measure
    return movements

@router.get("/cost-centers", response_model=List[str])
def get_cost_centers(db: Session = Depends(get_db)):
    results = db.query(Movement.cost_center).distinct().filter(Movement.cost_center.isnot(None)).all()
    cc_list = set([r[0] for r in results if r[0]])
    defaults = ["Planta Cleibert", "Planta Supervisor Sosa", "Serv. Generales", "Jumbo 325", "Laboratorio", "Transporte de Personal", "Camión de Almaz"]
    for d in defaults:
        cc_list.add(d)
    return sorted(list(cc_list))

@router.get("/{movement_id}", response_model=MovementResponse)
def get_movement(movement_id: int, db: Session = Depends(get_db)):
    m = db.query(Movement).filter(Movement.id == movement_id).first()
    if not m:
        raise HTTPException(status_code=404, detail="Movimiento no encontrado")
    for item in m.items:
        if item.product:
            item.product_name = item.product.name
            item.unit_of_measure = item.product.unit_of_measure
    return m

@router.post("", response_model=MovementResponse)
def create_movement(
    movement_in: MovementCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if not movement_in.items:
        raise HTTPException(status_code=400, detail="Debe incluir al menos un producto")
    max_num = db.query(func.max(Movement.movement_number)).scalar() or 0
    new_movement = Movement(
        movement_number=max_num + 1,
        movement_type=movement_in.movement_type,
        cost_center=movement_in.cost_center,
        registered_by=current_user.full_name or current_user.username,
        notes=movement_in.notes,
        status="activo",
        created_at=datetime.utcnow()
    )
    for item_in in movement_in.items:
        item = MovementItem(
            product_id=item_in.product_id,
            quantity=item_in.quantity,
            total_cost=item_in.total_cost,
            unit_cost=item_in.unit_cost or 0.0,
            notes=item_in.notes
        )
        new_movement.items.append(item)
    processed = process_movement(db, new_movement, user_name=current_user.username)
    for item in processed.items:
        if item.product:
            item.product_name = item.product.name
            item.unit_of_measure = item.product.unit_of_measure
    return processed

@router.post("/{movement_id}/void", response_model=MovementResponse)
def void_movement_endpoint(
    movement_id: int,
    void_in: MovementVoid,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(["admin", "supervisor"]))
):
    if not void_in.cancel_reason or len(void_in.cancel_reason.strip()) < 3:
        raise HTTPException(status_code=400, detail="Debe indicar el motivo de anulación")
    m = void_movement(db, movement_id, cancel_reason=void_in.cancel_reason.strip())
    for item in m.items:
        if item.product:
            item.product_name = item.product.name
            item.unit_of_measure = item.product.unit_of_measure
    return m
