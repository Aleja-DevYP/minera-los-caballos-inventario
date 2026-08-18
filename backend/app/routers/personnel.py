from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import or_
from ..database import get_db
from ..models import PersonalAutorizado, CentroCosto, Usuario
from ..schemas import PersonalAutorizadoCreate, PersonalAutorizadoResponse
from ..auth import require_role

router = APIRouter(prefix="/api/personnel", tags=["Personal Autorizado"])

@router.get("", response_model=List[PersonalAutorizadoResponse])
def listar_personal(buscar: Optional[str] = None, id_centro_costo: Optional[int] = None, db: Session = Depends(get_db)):
    query = db.query(PersonalAutorizado).filter(PersonalAutorizado.activo == True)
    if buscar:
        s = f"%{buscar}%"
        query = query.filter(or_(PersonalAutorizado.nombre_completo.ilike(s), PersonalAutorizado.cedula.ilike(s), PersonalAutorizado.cargo.ilike(s)))
    if id_centro_costo:
        query = query.filter(PersonalAutorizado.id_centro_costo == id_centro_costo)
    lista = query.order_by(PersonalAutorizado.nombre_completo.asc()).all()
    for p in lista:
        p.nombre_centro_costo = p.centro_costo.nombre if p.centro_costo else None
    return lista

@router.post("", response_model=PersonalAutorizadoResponse)
def registrar_personal(
    personal_in: PersonalAutorizadoCreate,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(require_role(["admin", "supervisor"]))
):
    ced_clean = personal_in.cedula.strip().upper()
    existente = db.query(PersonalAutorizado).filter(PersonalAutorizado.cedula == ced_clean).first()
    if existente:
        raise HTTPException(status_code=400, detail=f"Ya existe una persona registrada con la cédula {ced_clean}")
    p = PersonalAutorizado(
        cedula=ced_clean,
        nombre_completo=personal_in.nombre_completo.strip().upper(),
        cargo=personal_in.cargo.strip().upper(),
        id_centro_costo=personal_in.id_centro_costo,
        activo=True
    )
    db.add(p)
    db.commit()
    db.refresh(p)
    p.nombre_centro_costo = p.centro_costo.nombre if p.centro_costo else None
    return p
