from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import CentroCosto, Usuario
from ..schemas import CentroCostoCreate, CentroCostoResponse
from ..auth import require_role

router = APIRouter(prefix="/api/cost-centers", tags=["Centros de Costo"])

@router.get("", response_model=List[CentroCostoResponse])
def listar_centros_costo(db: Session = Depends(get_db)):
    return db.query(CentroCosto).filter(CentroCosto.activo == True).order_by(CentroCosto.nombre.asc()).all()

@router.post("", response_model=CentroCostoResponse)
def crear_centro_costo(
    data: CentroCostoCreate,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(require_role(["admin"]))
):
    nombre_clean = data.nombre.strip().upper()
    existente = db.query(CentroCosto).filter(CentroCosto.nombre == nombre_clean).first()
    if existente:
        raise HTTPException(status_code=400, detail=f"Ya existe el centro de costo '{nombre_clean}'")
    
    cc = CentroCosto(
        nombre=nombre_clean,
        descripcion=data.descripcion,
        activo=True
    )
    db.add(cc)
    db.commit()
    db.refresh(cc)
    return cc
