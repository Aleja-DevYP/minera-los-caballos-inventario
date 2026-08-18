from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Entrada, DetalleEntrada, Usuario, Proveedor, CentroCosto, PersonalAutorizado
from ..schemas import EntradaCreate, EntradaResponse, AnulacionRequest
from ..services.inventory import procesar_entrada, anular_entrada
from ..auth import get_current_user, require_role

router = APIRouter(prefix="/api/entries", tags=["Entradas de Almacén"])

@router.get("", response_model=List[EntradaResponse])
def listar_entradas(
    tipo_entrada: Optional[str] = None,
    id_proveedor: Optional[int] = None,
    numero_nota: Optional[str] = None,
    estado: Optional[str] = None,
    limite: int = Query(100, le=500),
    db: Session = Depends(get_db)
):
    q = db.query(Entrada)
    if tipo_entrada:
        q = q.filter(Entrada.tipo_entrada == tipo_entrada)
    if id_proveedor:
        q = q.filter(Entrada.id_proveedor == id_proveedor)
    if numero_nota:
        q = q.filter(Entrada.numero_nota_entrega.ilike(f"%{numero_nota}%"))
    if estado:
        q = q.filter(Entrada.estado == estado)
    entradas = q.order_by(Entrada.fecha.desc(), Entrada.id.desc()).limit(limite).all()
    for e in entradas:
        if e.proveedor:
            e.nombre_proveedor = e.proveedor.razon_social
        if e.centro_costo_destino:
            e.nombre_centro_costo_destino = e.centro_costo_destino.nombre
        if e.personal_recibe:
            e.nombre_personal_recibe = e.personal_recibe.nombre_completo
        for d in e.detalles:
            if d.producto:
                d.nombre_producto = d.producto.nombre
                d.unidad_medida = d.producto.unidad_medida.abreviatura if d.producto.unidad_medida else None
    return entradas

@router.get("/{id_entrada}", response_model=EntradaResponse)
def obtener_entrada(id_entrada: int, db: Session = Depends(get_db)):
    e = db.query(Entrada).filter(Entrada.id == id_entrada).first()
    if not e:
        raise HTTPException(status_code=404, detail="Entrada no encontrada")
    if e.proveedor:
        e.nombre_proveedor = e.proveedor.razon_social
    if e.centro_costo_destino:
        e.nombre_centro_costo_destino = e.centro_costo_destino.nombre
    if e.personal_recibe:
        e.nombre_personal_recibe = e.personal_recibe.nombre_completo
    for d in e.detalles:
        if d.producto:
            d.nombre_producto = d.producto.nombre
            d.unidad_medida = d.producto.unidad_medida.abreviatura if d.producto.unidad_medida else None
    return e

@router.post("", response_model=EntradaResponse)
def registrar_entrada(
    entrada_in: EntradaCreate,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(get_current_user)
):
    nueva_ent = Entrada(
        id_proveedor=entrada_in.id_proveedor,
        numero_nota_entrega=entrada_in.numero_nota_entrega.strip().upper() if entrada_in.numero_nota_entrega else None,
        tipo_entrada=entrada_in.tipo_entrada,
        id_centro_costo_destino=entrada_in.id_centro_costo_destino,
        id_personal_recibe=entrada_in.id_personal_recibe,
        archivo_anexo=entrada_in.archivo_anexo,
        observaciones=entrada_in.observaciones
    )
    res = procesar_entrada(db, nueva_ent, entrada_in.detalles, usuario_nombre=usuario.nombre_completo or usuario.nombre_usuario)
    if res.proveedor:
        res.nombre_proveedor = res.proveedor.razon_social
    if res.centro_costo_destino:
        res.nombre_centro_costo_destino = res.centro_costo_destino.nombre
    if res.personal_recibe:
        res.nombre_personal_recibe = res.personal_recibe.nombre_completo
    for d in res.detalles:
        if d.producto:
            d.nombre_producto = d.producto.nombre
            d.unidad_medida = d.producto.unidad_medida.abreviatura if d.producto.unidad_medida else None
    return res

@router.post("/{id_entrada}/void", response_model=EntradaResponse)
def anular_entrada_endpoint(
    id_entrada: int,
    anul_in: AnulacionRequest,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(require_role(["admin", "supervisor"]))
):
    e = anular_entrada(db, id_entrada, motivo=anul_in.motivo_anulacion.strip())
    if e.proveedor:
        e.nombre_proveedor = e.proveedor.razon_social
    for d in e.detalles:
        if d.producto:
            d.nombre_producto = d.producto.nombre
            d.unidad_medida = d.producto.unidad_medida.abreviatura if d.producto.unidad_medida else None
    return e
