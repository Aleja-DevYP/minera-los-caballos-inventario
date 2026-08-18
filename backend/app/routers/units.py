from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import UnidadMedida, Usuario
from ..schemas import UnidadMedidaCreate, UnidadMedidaResponse
from ..auth import require_role

router = APIRouter(prefix="/api/units", tags=["Unidades de Medida"])

@router.get("", response_model=List[UnidadMedidaResponse])
def listar_unidades(db: Session = Depends(get_db)):
    return db.query(UnidadMedida).filter(UnidadMedida.activo == True).order_by(UnidadMedida.nombre.asc()).all()

@router.post("", response_model=UnidadMedidaResponse)
def crear_unidad(
    unidad_in: UnidadMedidaCreate,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(require_role(["admin", "supervisor"]))
):
    abrv_clean = unidad_in.abreviatura.strip().upper()
    nom_clean = unidad_in.nombre.strip().upper()
    existente = db.query(UnidadMedida).filter((UnidadMedida.abreviatura == abrv_clean) | (UnidadMedida.nombre == nom_clean)).first()
    if existente:
        raise HTTPException(status_code=400, detail="La unidad de medida o abreviatura ya existe")
    u = UnidadMedida(nombre=nom_clean, abreviatura=abrv_clean, activo=True)
    db.add(u)
    db.commit()
    db.refresh(u)
    return u
