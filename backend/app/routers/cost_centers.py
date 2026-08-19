from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import CentroCosto, Usuario
from ..schemas import CentroCostoCreate, CentroCostoUpdate, CentroCostoResponse
from ..auth import require_role

router = APIRouter(prefix="/api/cost-centers", tags=["Centros de Costo"])

@router.get("", response_model=List[CentroCostoResponse])
def listar_centros_costo(db: Session = Depends(get_db)):
    return db.query(CentroCosto).filter(CentroCosto.activo == True).order_by(CentroCosto.nombre.asc()).all()

@router.post("", response_model=CentroCostoResponse)
def crear_centro_costo(
    data: CentroCostoCreate,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(require_role(["admin", "supervisor"]))
):
    nombre_clean = data.nombre.strip().upper()
    existente = db.query(CentroCosto).filter(CentroCosto.nombre == nombre_clean).first()
    if existente:
        if not existente.activo:
            existente.activo = True
            existente.descripcion = data.descripcion
            db.commit()
            db.refresh(existente)
            return existente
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

@router.put("/{id}", response_model=CentroCostoResponse)
def actualizar_centro_costo(
    id: int,
    data: CentroCostoUpdate,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(require_role(["admin", "supervisor"]))
):
    cc = db.query(CentroCosto).filter(CentroCosto.id == id).first()
    if not cc:
        raise HTTPException(status_code=404, detail="Centro de costo no encontrado")
    
    if data.nombre is not None and data.nombre.strip():
        nombre_clean = data.nombre.strip().upper()
        existente = db.query(CentroCosto).filter(CentroCosto.nombre == nombre_clean, CentroCosto.id != id).first()
        if existente:
            raise HTTPException(status_code=400, detail=f"Ya existe otro centro de costo llamado '{nombre_clean}'")
        cc.nombre = nombre_clean
    
    if data.descripcion is not None:
        cc.descripcion = data.descripcion.strip()
        
    if data.activo is not None:
        cc.activo = data.activo
        
    db.commit()
    db.refresh(cc)
    return cc

@router.delete("/{id}")
def eliminar_centro_costo(
    id: int,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(require_role(["admin", "supervisor"]))
):
    cc = db.query(CentroCosto).filter(CentroCosto.id == id).first()
    if not cc:
        raise HTTPException(status_code=404, detail="Centro de costo no encontrado")
    
    cc.activo = False
    db.commit()
    return {"message": f"Centro de costo '{cc.nombre}' eliminado/desactivado con éxito"}
