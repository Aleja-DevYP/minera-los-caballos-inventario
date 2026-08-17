from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import or_
from ..database import get_db
from ..models import Producto, Categoria, Usuario
from ..schemas import ProductoCreate, ProductoUpdate, ProductoResponse
from ..auth import require_role

router = APIRouter(prefix="/api/products", tags=["Productos"])

@router.get("", response_model=List[ProductoResponse])
def listar_productos(
    buscar: Optional[str] = None,
    id_categoria: Optional[int] = None,
    categoria: Optional[str] = None,
    estado: Optional[str] = None,
    solo_stock_bajo: bool = False,
    db: Session = Depends(get_db)
):
    query = db.query(Producto)
    if buscar:
        s = f"%{buscar}%"
        if buscar.isdigit():
            query = query.filter(or_(Producto.nombre.ilike(s), Producto.categoria.ilike(s), Producto.id == int(buscar)))
        else:
            query = query.filter(or_(Producto.nombre.ilike(s), Producto.categoria.ilike(s)))
    if id_categoria:
        query = query.filter(Producto.id_categoria == id_categoria)
    elif categoria:
        query = query.filter(Producto.categoria == categoria)
    if estado:
        query = query.filter(Producto.estado == estado)
    if solo_stock_bajo:
        query = query.filter(Producto.stock_actual <= Producto.stock_minimo, Producto.estado == "activo")
    productos = query.order_by(Producto.id.asc()).all()
    for p in productos:
        if p.categoria_rel:
            p.nombre_categoria = p.categoria_rel.nombre
        else:
            p.nombre_categoria = p.categoria
    return productos

@router.get("/{id_producto}", response_model=ProductoResponse)
def obtener_producto(id_producto: int, db: Session = Depends(get_db)):
    producto = db.query(Producto).filter(Producto.id == id_producto).first()
    if not producto:
        raise HTTPException(status_code=404, detail="Producto no encontrado")
    if producto.categoria_rel:
        producto.nombre_categoria = producto.categoria_rel.nombre
    else:
        producto.nombre_categoria = producto.categoria
    return producto

@router.post("", response_model=ProductoResponse)
def crear_producto(
    producto_in: ProductoCreate,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(require_role(["admin", "supervisor"]))
):
    if producto_in.id:
        existente = db.query(Producto).filter(Producto.id == producto_in.id).first()
        if existente:
            raise HTTPException(status_code=400, detail=f"Ya existe un producto con el ID {producto_in.id}")
    cat_nombre = producto_in.categoria.strip().upper() if producto_in.categoria else None
    id_cat = producto_in.id_categoria
    if id_cat:
        cat_obj = db.query(Categoria).filter(Categoria.id == id_cat).first()
        if cat_obj and not cat_nombre:
            cat_nombre = cat_obj.nombre
    elif cat_nombre:
        cat_obj = db.query(Categoria).filter(Categoria.nombre == cat_nombre).first()
        if not cat_obj:
            cat_obj = Categoria(nombre=cat_nombre, activo=True)
            db.add(cat_obj)
            db.flush()
        id_cat = cat_obj.id
    
    producto = Producto(
        id=producto_in.id,
        nombre=producto_in.nombre.strip().upper(),
        id_categoria=id_cat,
        categoria=cat_nombre or "GENERAL",
        unidad_medida=producto_in.unidad_medida.strip().upper(),
        stock_minimo=producto_in.stock_minimo,
        stock_actual=0.0,
        costo_unitario_promedio=0.0,
        costo_total=0.0,
        estado="activo"
    )
    db.add(producto)
    db.commit()
    db.refresh(producto)
    producto.nombre_categoria = cat_nombre or "GENERAL"
    return producto

@router.put("/{id_producto}", response_model=ProductoResponse)
def actualizar_producto(
    id_producto: int,
    producto_in: ProductoUpdate,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(require_role(["admin", "supervisor"]))
):
    producto = db.query(Producto).filter(Producto.id == id_producto).first()
    if not producto:
        raise HTTPException(status_code=404, detail="Producto no encontrado")
    if producto_in.nombre is not None:
        producto.nombre = producto_in.nombre.strip().upper()
    if producto_in.id_categoria is not None:
        producto.id_categoria = producto_in.id_categoria
        cat = db.query(Categoria).filter(Categoria.id == producto_in.id_categoria).first()
        if cat:
            producto.categoria = cat.nombre
    elif producto_in.categoria is not None:
        producto.categoria = producto_in.categoria.strip().upper()
    if producto_in.unidad_medida is not None:
        producto.unidad_medida = producto_in.unidad_medida.strip().upper()
    if producto_in.stock_minimo is not None:
        producto.stock_minimo = producto_in.stock_minimo
    if producto_in.estado is not None:
        producto.estado = producto_in.estado
    db.commit()
    db.refresh(producto)
    if producto.categoria_rel:
        producto.nombre_categoria = producto.categoria_rel.nombre
    else:
        producto.nombre_categoria = producto.categoria
    return producto
