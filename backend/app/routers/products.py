from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import or_
from ..database import get_db
from ..models import Product, User
from ..schemas import ProductCreate, ProductUpdate, ProductResponse
from ..auth import require_role

router = APIRouter(prefix="/api/products", tags=["Productos"])

@router.get("", response_model=List[ProductResponse])
def get_products(
    search: Optional[str] = None,
    category: Optional[str] = None,
    status: Optional[str] = None,
    low_stock_only: bool = False,
    db: Session = Depends(get_db)
):
    query = db.query(Product)
    if search:
        s = f"%{search}%"
        if search.isdigit():
            query = query.filter(or_(Product.name.ilike(s), Product.category.ilike(s), Product.id == int(search)))
        else:
            query = query.filter(or_(Product.name.ilike(s), Product.category.ilike(s)))
    if category:
        query = query.filter(Product.category == category)
    if status:
        query = query.filter(Product.status == status)
    if low_stock_only:
        query = query.filter(Product.current_stock <= Product.min_stock, Product.status == "activo")
    return query.order_by(Product.id.asc()).all()

@router.get("/categories", response_model=List[str])
def get_categories(db: Session = Depends(get_db)):
    results = db.query(Product.category).distinct().filter(Product.category.isnot(None)).all()
    return sorted([r[0] for r in results if r[0]])

@router.get("/{product_id}", response_model=ProductResponse)
def get_product(product_id: int, db: Session = Depends(get_db)):
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Producto no encontrado")
    return product

@router.post("", response_model=ProductResponse)
def create_product(
    product_in: ProductCreate,
    db: Session = Depends(get_db),
    user: User = Depends(require_role(["admin", "supervisor"]))
):
    if product_in.id:
        existing = db.query(Product).filter(Product.id == product_in.id).first()
        if existing:
            raise HTTPException(status_code=400, detail=f"Ya existe un producto con el ID {product_in.id}")
    product = Product(
        id=product_in.id,
        name=product_in.name.strip().upper(),
        category=product_in.category.strip().upper() if product_in.category else "GENERAL",
        unit_of_measure=product_in.unit_of_measure.strip().upper(),
        min_stock=product_in.min_stock,
        current_stock=0.0,
        avg_unit_cost=0.0,
        total_cost=0.0,
        status="activo"
    )
    db.add(product)
    db.commit()
    db.refresh(product)
    return product

@router.put("/{product_id}", response_model=ProductResponse)
def update_product(
    product_id: int,
    product_in: ProductUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(require_role(["admin", "supervisor"]))
):
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Producto no encontrado")
    if product_in.name is not None:
        product.name = product_in.name.strip().upper()
    if product_in.category is not None:
        product.category = product_in.category.strip().upper()
    if product_in.unit_of_measure is not None:
        product.unit_of_measure = product_in.unit_of_measure.strip().upper()
    if product_in.min_stock is not None:
        product.min_stock = product_in.min_stock
    if product_in.status is not None:
        product.status = product_in.status
    db.commit()
    db.refresh(product)
    return product
