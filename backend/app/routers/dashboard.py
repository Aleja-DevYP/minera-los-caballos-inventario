from datetime import datetime
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from ..database import get_db
from ..models import Product, Movement, MovementItem
from ..schemas import DashboardStats

router = APIRouter(prefix="/api/dashboard", tags=["Dashboard"])

@router.get("/stats", response_model=DashboardStats)
def get_dashboard_stats(db: Session = Depends(get_db)):
    total_products = db.query(Product).count()
    active_products = db.query(Product).filter(Product.status == "activo").count()
    products_with_stock = db.query(Product).filter(Product.current_stock > 0, Product.status == "activo").count()
    total_val = db.query(func.sum(Product.total_cost)).filter(Product.status == "activo").scalar() or 0.0
    low_stock = db.query(Product).filter(
        Product.current_stock <= Product.min_stock,
        Product.status == "activo"
    ).count()
    stockouts = db.query(func.sum(Product.stockout_count)).scalar() or 0
    now = datetime.utcnow()
    first_day = datetime(now.year, now.month, 1)
    monthly_entries = (
        db.query(func.sum(MovementItem.quantity), func.sum(MovementItem.total_cost))
        .join(Movement)
        .filter(Movement.movement_type == "entrada", Movement.status == "activo", Movement.created_at >= first_day)
        .first()
    )
    monthly_exits = (
        db.query(func.sum(MovementItem.quantity), func.sum(MovementItem.total_cost))
        .join(Movement)
        .filter(Movement.movement_type == "salida", Movement.status == "activo", Movement.created_at >= first_day)
        .first()
    )
    return DashboardStats(
        total_products=total_products,
        active_products=active_products,
        products_with_stock=products_with_stock,
        total_inventory_value_usd=round(total_val, 2),
        low_stock_alerts=low_stock,
        stockouts_count=int(stockouts),
        monthly_entries_qty=round(monthly_entries[0] or 0.0, 2),
        monthly_entries_val=round(monthly_entries[1] or 0.0, 2),
        monthly_exits_qty=round(monthly_exits[0] or 0.0, 2),
        monthly_exits_val=round(monthly_exits[1] or 0.0, 2),
    )

@router.get("/chart-data")
def get_chart_data(db: Session = Depends(get_db)):
    top_products = (
        db.query(Product.name, Product.total_cost, Product.current_stock, Product.unit_of_measure)
        .filter(Product.status == "activo", Product.total_cost > 0)
        .order_by(Product.total_cost.desc())
        .limit(7)
        .all()
    )
    by_cost_center = (
        db.query(Movement.cost_center, func.sum(MovementItem.total_cost))
        .join(MovementItem)
        .filter(Movement.movement_type == "salida", Movement.status == "activo", Movement.cost_center.isnot(None))
        .group_by(Movement.cost_center)
        .order_by(func.sum(MovementItem.total_cost).desc())
        .limit(6)
        .all()
    )
    return {
        "top_products": [{"name": p[0], "value": round(p[1], 2), "stock": p[2], "umb": p[3]} for p in top_products],
        "cost_centers": [{"area": c[0], "total_usd": round(c[1], 2)} for c in by_cost_center if c[0]]
    }
