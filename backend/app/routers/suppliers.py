from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import or_
from ..database import get_db
from ..models import Proveedor, Usuario
from ..schemas import ProveedorCreate, ProveedorUpdate, ProveedorResponse
from ..auth import require_role

router = APIRouter(prefix="/api/suppliers", tags=["Proveedores"])

@router.get("", response_model=List[ProveedorResponse])
def listar_proveedores(
    buscar: Optional[str] = None,
    activo: Optional[bool] = None,
    db: Session = Depends(get_db)
):
    query = db.query(Proveedor)
    if buscar:
        s = f"%{buscar}%"
        query = query.filter(or_(
            Proveedor.razon_social.ilike(s),
            Proveedor.nombre_comercial.ilike(s),
            Proveedor.documento_fiscal.ilike(s)
        ))
    if activo is not None:
        query = query.filter(Proveedor.activo == activo)
    return query.order_by(Proveedor.razon_social.asc()).all()

@router.get("/{id_proveedor}", response_model=ProveedorResponse)
def obtener_proveedor(id_proveedor: int, db: Session = Depends(get_db)):
    prov = db.query(Proveedor).filter(Proveedor.id == id_proveedor).first()
    if not prov:
        raise HTTPException(status_code=404, detail="Proveedor no encontrado")
    return prov

@router.post("", response_model=ProveedorResponse)
def crear_proveedor(
    proveedor_in: ProveedorCreate,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(require_role(["admin", "supervisor"]))
):
    if proveedor_in.documento_fiscal:
        doc_clean = proveedor_in.documento_fiscal.strip().upper()
        existente = db.query(Proveedor).filter(Proveedor.documento_fiscal == doc_clean).first()
        if existente:
            raise HTTPException(status_code=400, detail=f"Ya existe un proveedor con el documento '{doc_clean}'")
    else:
        doc_clean = None
    
    prov = Proveedor(
        razon_social=proveedor_in.razon_social.strip().upper(),
        documento_fiscal=doc_clean,
        nombre_comercial=proveedor_in.nombre_comercial.strip().upper() if proveedor_in.nombre_comercial else None,
        telefono=proveedor_in.telefono,
        correo=proveedor_in.correo,
        direccion=proveedor_in.direccion,
        persona_contacto=proveedor_in.persona_contacto,
        activo=proveedor_in.activo
    )
    db.add(prov)
    db.commit()
    db.refresh(prov)
    return prov

@router.put("/{id_proveedor}", response_model=ProveedorResponse)
def actualizar_proveedor(
    id_proveedor: int,
    proveedor_in: ProveedorUpdate,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(require_role(["admin", "supervisor"]))
):
    prov = db.query(Proveedor).filter(Proveedor.id == id_proveedor).first()
    if not prov:
        raise HTTPException(status_code=404, detail="Proveedor no encontrado")
    if proveedor_in.razon_social is not None:
        prov.razon_social = proveedor_in.razon_social.strip().upper()
    if proveedor_in.documento_fiscal is not None:
        prov.documento_fiscal = proveedor_in.documento_fiscal.strip().upper()
    if proveedor_in.nombre_comercial is not None:
        prov.nombre_comercial = proveedor_in.nombre_comercial.strip().upper()
    if proveedor_in.telefono is not None:
        prov.telefono = proveedor_in.telefono
    if proveedor_in.correo is not None:
        prov.correo = proveedor_in.correo
    if proveedor_in.direccion is not None:
        prov.direccion = proveedor_in.direccion
    if proveedor_in.persona_contacto is not None:
        prov.persona_contacto = proveedor_in.persona_contacto
    if proveedor_in.activo is not None:
        prov.activo = proveedor_in.activo
    db.commit()
    db.refresh(prov)
    return prov
