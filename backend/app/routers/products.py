from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import or_
from ..database import get_db
from ..models import Producto, Inventario, Categoria, UnidadMedida, Usuario
from ..schemas import ProductoCreate, ProductoResponse, InventarioResponse
from ..auth import require_role

router = APIRouter(prefix="/api/products", tags=["Productos"])

@router.get("", response_model=List[ProductoResponse])
def listar_productos(
    buscar: Optional[str] = None,
    id_categoria: Optional[int] = None,
    estado: Optional[str] = None,
    solo_stock_bajo: bool = False,
    db: Session = Depends(get_db)
):
    q = db.query(Producto).options(
        joinedload(Producto.inventario),
        joinedload(Producto.categoria),
        joinedload(Producto.unidad_medida)
    )
    if buscar:
        s = f"%{buscar}%"
        if buscar.isdigit():
            q = q.filter(or_(Producto.nombre.ilike(s), Producto.id == int(buscar)))
        else:
            q = q.filter(Producto.nombre.ilike(s))
    if id_categoria:
        q = q.filter(Producto.id_categoria == id_categoria)
    if estado:
        q = q.filter(Producto.estado == estado)
    
    productos = q.order_by(Producto.id.asc()).all()
    res = []
    for p in productos:
        if solo_stock_bajo and p.inventario and p.inventario.stock_actual > p.inventario.stock_minimo:
            continue
        
        p.nombre_categoria = p.categoria.nombre if p.categoria else None
        p.unidad_medida_abreviatura = p.unidad_medida.abreviatura if p.unidad_medida else None
        p.unidad_medida_nombre = p.unidad_medida.nombre if p.unidad_medida else None
        res.append(p)
    return res

@router.get("/{id_producto}", response_model=ProductoResponse)
def obtener_producto(id_producto: int, db: Session = Depends(get_db)):
    p = db.query(Producto).options(
        joinedload(Producto.inventario),
        joinedload(Producto.categoria),
        joinedload(Producto.unidad_medida)
    ).filter(Producto.id == id_producto).first()
    if not p:
        raise HTTPException(status_code=404, detail="Producto no encontrado")
    p.nombre_categoria = p.categoria.nombre if p.categoria else None
    p.unidad_medida_abreviatura = p.unidad_medida.abreviatura if p.unidad_medida else None
    p.unidad_medida_nombre = p.unidad_medida.nombre if p.unidad_medida else None
    return p

@router.post("", response_model=ProductoResponse)
def crear_producto(
    prod_in: ProductoCreate,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(require_role(["admin", "supervisor"]))
):
    nombre_clean = prod_in.nombre.strip().upper()
    existente = db.query(Producto).filter(Producto.nombre == nombre_clean).first()
    if existente:
        raise HTTPException(status_code=400, detail=f"Ya existe un producto con el nombre '{nombre_clean}' (SKU: {existente.id})")
    
    prod = Producto(
        nombre=nombre_clean,
        id_categoria=prod_in.id_categoria,
        id_unidad_medida=prod_in.id_unidad_medida,
        descripcion=prod_in.descripcion,
        estado=prod_in.estado
    )
    db.add(prod)
    db.commit()
    db.refresh(prod)
    
    inv = Inventario(
        id_producto=prod.id,
        stock_minimo=prod_in.stock_minimo or 0.0,
        stock_actual=prod_in.stock_inicial or 0.0,
        costo_unitario_promedio=prod_in.costo_unitario_inicial or 0.0,
        costo_total=(prod_in.stock_inicial or 0.0) * (prod_in.costo_unitario_inicial or 0.0)
    )
    db.add(inv)
    db.commit()
    db.refresh(prod)
    
    prod.nombre_categoria = prod.categoria.nombre if prod.categoria else None
    prod.unidad_medida_abreviatura = prod.unidad_medida.abreviatura if prod.unidad_medida else None
    prod.unidad_medida_nombre = prod.unidad_medida.nombre if prod.unidad_medida else None
    return prod
