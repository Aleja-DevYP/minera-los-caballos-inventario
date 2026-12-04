from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session, joinedload
from ..database import get_db
from ..models import Salida, DetalleSalida, Usuario, CentroCosto, PersonalAutorizado, Producto
from ..schemas import SalidaCreate, SalidaResponse, AnulacionRequest
from ..services.inventory import procesar_salida, anular_salida
from ..auth import get_current_user, require_role

router = APIRouter(prefix="/api/exits", tags=["Salidas de Almacén"])

@router.get("", response_model=List[SalidaResponse])
def listar_salidas(
    id_centro_costo: Optional[int] = None,
    id_personal_autorizado: Optional[int] = None,
    estado: Optional[str] = None,
    limite: int = Query(100, le=500),
    db: Session = Depends(get_db)
):
    q = db.query(Salida).options(
        joinedload(Salida.centro_costo),
        joinedload(Salida.personal_autorizado),
        joinedload(Salida.detalles).joinedload(DetalleSalida.producto).joinedload(Producto.unidad_medida)
    )
    if id_centro_costo:
        q = q.filter(Salida.id_centro_costo == id_centro_costo)
    if id_personal_autorizado:
        q = q.filter(Salida.id_personal_autorizado == id_personal_autorizado)
    if estado:
        q = q.filter(Salida.estado == estado)
    salidas = q.order_by(Salida.fecha.desc(), Salida.id.desc()).limit(limite).all()
    for s in salidas:
        if s.centro_costo:
            s.nombre_centro_costo = s.centro_costo.nombre
        if s.personal_autorizado:
            s.nombre_personal_autorizado = s.personal_autorizado.nombre_completo
            s.cargo_personal_autorizado = s.personal_autorizado.cargo
        for d in s.detalles:
            if d.producto:
                d.nombre_producto = d.producto.nombre
                d.unidad_medida = d.producto.unidad_medida.abreviatura if d.producto.unidad_medida else None
    return salidas

@router.get("/{id_salida}", response_model=SalidaResponse)
def obtener_salida(id_salida: int, db: Session = Depends(get_db)):
    s = db.query(Salida).options(
        joinedload(Salida.centro_costo),
        joinedload(Salida.personal_autorizado),
        joinedload(Salida.detalles).joinedload(DetalleSalida.producto).joinedload(Producto.unidad_medida)
    ).filter(Salida.id == id_salida).first()
    if not s:
        raise HTTPException(status_code=404, detail="Salida no encontrada")
    if s.centro_costo:
        s.nombre_centro_costo = s.centro_costo.nombre
    if s.personal_autorizado:
        s.nombre_personal_autorizado = s.personal_autorizado.nombre_completo
        s.cargo_personal_autorizado = s.personal_autorizado.cargo
    for d in s.detalles:
        if d.producto:
            d.nombre_producto = d.producto.nombre
            d.unidad_medida = d.producto.unidad_medida.abreviatura if d.producto.unidad_medida else None
    return s

@router.post("", response_model=SalidaResponse)
def registrar_salida(
    salida_in: SalidaCreate,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(get_current_user)
):
    try:
        salida = Salida(
            id_centro_costo=salida_in.id_centro_costo,
            id_personal_autorizado=salida_in.id_personal_autorizado,
            tipo_salida=salida_in.tipo_salida,
            observaciones=salida_in.observaciones,
            registrado_por=usuario.nombre_completo or usuario.nombre_usuario
        )
        return procesar_salida(
            db=db,
            salida=salida,
            items_data=salida_in.detalles,
            usuario_nombre=usuario.nombre_completo or usuario.nombre_usuario
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/{id_salida}/void", response_model=SalidaResponse)
def anular_salida_endpoint(
    id_salida: int,
    data: AnulacionRequest,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(require_role(["admin"]))
):
    try:
        salida = anular_salida(
            db=db,
            id_salida=id_salida,
            motivo=data.motivo_anulacion
        )
        return salida
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
