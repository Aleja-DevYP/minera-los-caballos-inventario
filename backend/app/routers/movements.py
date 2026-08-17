from typing import List, Optional
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, or_
from ..database import get_db
from ..models import Movimiento, DetalleMovimiento, Usuario, CentroCosto, Proveedor
from ..schemas import MovimientoCreate, MovimientoResponse, MovimientoAnular
from ..services.inventory import procesar_movimiento, anular_movimiento
from ..auth import get_current_user, require_role

router = APIRouter(prefix="/api/movements", tags=["Movimientos y Vales de Almacén"])

@router.get("", response_model=List[MovimientoResponse])
def listar_movimientos(
    tipo_movimiento: Optional[str] = None,
    tipo_documento: Optional[str] = None,
    numero_documento: Optional[str] = None,
    estado: Optional[str] = None,
    id_producto: Optional[int] = None,
    id_proveedor: Optional[int] = None,
    centro_costo: Optional[str] = None,
    buscar: Optional[str] = None,
    limite: int = Query(100, le=500),
    db: Session = Depends(get_db)
):
    query = db.query(Movimiento)
    if tipo_movimiento:
        query = query.filter(Movimiento.tipo_movimiento == tipo_movimiento)
    if tipo_documento:
        query = query.filter(Movimiento.tipo_documento == tipo_documento)
    if numero_documento:
        query = query.filter(Movimiento.numero_documento.ilike(f"%{numero_documento}%"))
    if estado:
        query = query.filter(Movimiento.estado == estado)
    if id_proveedor:
        query = query.filter(Movimiento.id_proveedor == id_proveedor)
    if centro_costo:
        query = query.filter(Movimiento.centro_costo == centro_costo)
    if buscar:
        s = f"%{buscar}%"
        query = query.filter(or_(
            Movimiento.numero_documento.ilike(s),
            Movimiento.receptor_solicitante.ilike(s),
            Movimiento.notas.ilike(s),
            Movimiento.centro_costo.ilike(s)
        ))
    if id_producto:
        query = query.join(DetalleMovimiento).filter(DetalleMovimiento.id_producto == id_producto)
    
    movimientos = query.order_by(Movimiento.fecha_registro.desc(), Movimiento.id.desc()).limit(limite).all()
    for m in movimientos:
        if m.proveedor_rel:
            m.nombre_proveedor = m.proveedor_rel.razon_social
        for item in m.detalles:
            if item.producto:
                item.nombre_producto = item.producto.nombre
                item.unidad_medida = item.producto.unidad_medida
    return movimientos

@router.get("/cost-centers", response_model=List[str])
def listar_centros_costo(db: Session = Depends(get_db)):
    resultados = db.query(CentroCosto.nombre).filter(CentroCosto.activo == True).all()
    return sorted([r[0] for r in resultados if r[0]])

@router.get("/{id_movimiento}", response_model=MovimientoResponse)
def obtener_movimiento(id_movimiento: int, db: Session = Depends(get_db)):
    m = db.query(Movimiento).filter(Movimiento.id == id_movimiento).first()
    if not m:
        raise HTTPException(status_code=404, detail="Movimiento no encontrado")
    if m.proveedor_rel:
        m.nombre_proveedor = m.proveedor_rel.razon_social
    for item in m.detalles:
        if item.producto:
            item.nombre_producto = item.producto.nombre
            item.unidad_medida = item.producto.unidad_medida
    return m

@router.post("", response_model=MovimientoResponse)
def registrar_movimiento(
    movimiento_in: MovimientoCreate,
    db: Session = Depends(get_db),
    usuario_actual: Usuario = Depends(get_current_user)
):
    if not movimiento_in.detalles:
        raise HTTPException(status_code=400, detail="Debe incluir al menos un producto en la nota de entrega / vale")
    max_num = db.query(func.max(Movimiento.numero_movimiento)).scalar() or 0
    nuevo_mov = Movimiento(
        numero_movimiento=max_num + 1,
        tipo_movimiento=movimiento_in.tipo_movimiento,
        tipo_documento=movimiento_in.tipo_documento or "nota_entrega",
        numero_documento=movimiento_in.numero_documento.strip().upper() if movimiento_in.numero_documento else None,
        archivo_anexo=movimiento_in.archivo_anexo,
        id_proveedor=movimiento_in.id_proveedor,
        centro_costo=movimiento_in.centro_costo,
        receptor_solicitante=movimiento_in.receptor_solicitante.strip().upper() if movimiento_in.receptor_solicitante else None,
        registrado_por=usuario_actual.nombre_completo or usuario_actual.nombre_usuario,
        notas=movimiento_in.notas,
        estado="activo",
        fecha_registro=datetime.utcnow()
    )
    for item_in in movimiento_in.detalles:
        item = DetalleMovimiento(
            id_producto=item_in.id_producto,
            cantidad=item_in.cantidad,
            costo_total=item_in.costo_total,
            costo_unitario=item_in.costo_unitario or 0.0,
            notas=item_in.notas
        )
        nuevo_mov.detalles.append(item)
    procesado = procesar_movimiento(db, nuevo_mov, nombre_usuario=usuario_actual.nombre_usuario)
    if procesado.proveedor_rel:
        procesado.nombre_proveedor = procesado.proveedor_rel.razon_social
    for item in procesado.detalles:
        if item.producto:
            item.nombre_producto = item.producto.nombre
            item.unidad_medida = item.producto.unidad_medida
    return procesado

@router.post("/{id_movimiento}/void", response_model=MovimientoResponse)
def anular_movimiento_endpoint(
    id_movimiento: int,
    anular_in: MovimientoAnular,
    db: Session = Depends(get_db),
    usuario_actual: Usuario = Depends(require_role(["admin", "supervisor"]))
):
    if not anular_in.motivo_anulacion or len(anular_in.motivo_anulacion.strip()) < 3:
        raise HTTPException(status_code=400, detail="Debe indicar el motivo de anulación")
    m = anular_movimiento(db, id_movimiento, motivo_anulacion=anular_in.motivo_anulacion.strip())
    if m.proveedor_rel:
        m.nombre_proveedor = m.proveedor_rel.razon_social
    for item in m.detalles:
        if item.producto:
            item.nombre_producto = item.producto.nombre
            item.unidad_medida = item.producto.unidad_medida
    return m
