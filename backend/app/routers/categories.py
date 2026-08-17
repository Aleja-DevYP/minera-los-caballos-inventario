from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from ..database import get_db
from ..models import Categoria, Producto, Usuario
from ..schemas import CategoriaCreate, CategoriaUpdate, CategoriaResponse
from ..auth import require_role

router = APIRouter(prefix="/api/categories", tags=["Categorías de Productos"])

@router.get("", response_model=List[CategoriaResponse])
def listar_categorias(db: Session = Depends(get_db)):
    categorias = db.query(Categoria).order_by(Categoria.nombre.asc()).all()
    for c in categorias:
        c.total_productos = db.query(Producto).filter(Producto.id_categoria == c.id).count()
    return categorias

@router.get("/{id_categoria}", response_model=CategoriaResponse)
def obtener_categoria(id_categoria: int, db: Session = Depends(get_db)):
    categoria = db.query(Categoria).filter(Categoria.id == id_categoria).first()
    if not categoria:
        raise HTTPException(status_code=404, detail="Categoría no encontrada")
    categoria.total_productos = db.query(Producto).filter(Producto.id_categoria == categoria.id).count()
    return categoria

@router.post("", response_model=CategoriaResponse)
def crear_categoria(
    categoria_in: CategoriaCreate,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(require_role(["admin", "supervisor"]))
):
    nombre_norm = categoria_in.nombre.strip().upper()
    existente = db.query(Categoria).filter(Categoria.nombre == nombre_norm).first()
    if existente:
        raise HTTPException(status_code=400, detail=f"Ya existe una categoría con el nombre '{nombre_norm}'")
    cat = Categoria(
        nombre=nombre_norm,
        descripcion=categoria_in.descripcion,
        activo=categoria_in.activo
    )
    db.add(cat)
    db.commit()
    db.refresh(cat)
    cat.total_productos = 0
    return cat

@router.put("/{id_categoria}", response_model=CategoriaResponse)
def actualizar_categoria(
    id_categoria: int,
    categoria_in: CategoriaUpdate,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(require_role(["admin", "supervisor"]))
):
    cat = db.query(Categoria).filter(Categoria.id == id_categoria).first()
    if not cat:
        raise HTTPException(status_code=404, detail="Categoría no encontrada")
    if categoria_in.nombre is not None:
        cat.nombre = categoria_in.nombre.strip().upper()
    if categoria_in.descripcion is not None:
        cat.descripcion = categoria_in.descripcion
    if categoria_in.activo is not None:
        cat.activo = categoria_in.activo
    db.commit()
    db.refresh(cat)
    cat.total_productos = db.query(Producto).filter(Producto.id_categoria == cat.id).count()
    return cat
