from datetime import datetime
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from ..database import get_db
from ..models import Producto, Movimiento, DetalleMovimiento, Categoria, Proveedor
from ..schemas import EstadisticasDashboard

router = APIRouter(prefix="/api/dashboard", tags=["Dashboard"])

@router.get("/stats", response_model=EstadisticasDashboard)
def obtener_estadisticas(db: Session = Depends(get_db)):
    total_prod = db.query(Producto).count()
    prod_activos = db.query(Producto).filter(Producto.estado == "activo").count()
    prod_con_stock = db.query(Producto).filter(Producto.stock_actual > 0, Producto.estado == "activo").count()
    total_cat = db.query(Categoria).filter(Categoria.activo == True).count()
    total_prov = db.query(Proveedor).filter(Proveedor.activo == True).count()
    total_val = db.query(func.sum(Producto.costo_total)).filter(Producto.estado == "activo").scalar() or 0.0
    stock_bajo = db.query(Producto).filter(
        Producto.stock_actual <= Producto.stock_minimo,
        Producto.estado == "activo"
    ).count()
    quiebres = db.query(func.sum(Producto.contador_quiebres)).scalar() or 0
    now = datetime.utcnow()
    primer_dia = datetime(now.year, now.month, 1)
    entradas_mes = (
        db.query(func.sum(DetalleMovimiento.cantidad), func.sum(DetalleMovimiento.costo_total))
        .join(Movimiento)
        .filter(Movimiento.tipo_movimiento == "entrada", Movimiento.estado == "activo", Movimiento.fecha_registro >= primer_dia)
        .first()
    )
    salidas_mes = (
        db.query(func.sum(DetalleMovimiento.cantidad), func.sum(DetalleMovimiento.costo_total))
        .join(Movimiento)
        .filter(Movimiento.tipo_movimiento == "salida", Movimiento.estado == "activo", Movimiento.fecha_registro >= primer_dia)
        .first()
    )
    return EstadisticasDashboard(
        total_productos=total_prod,
        productos_activos=prod_activos,
        productos_con_stock=prod_con_stock,
        total_categorias=total_cat,
        total_proveedores=total_prov,
        valor_total_inventario_usd=round(total_val, 2),
        alertas_stock_minimo=stock_bajo,
        total_quiebres_stock=int(quiebres),
        entradas_mes_cantidad=round(entradas_mes[0] or 0.0, 2),
        entradas_mes_valor=round(entradas_mes[1] or 0.0, 2),
        salidas_mes_cantidad=round(salidas_mes[0] or 0.0, 2),
        salidas_mes_valor=round(salidas_mes[1] or 0.0, 2),
    )

@router.get("/chart-data")
def datos_graficos(db: Session = Depends(get_db)):
    top_productos = (
        db.query(Producto.nombre, Producto.costo_total, Producto.stock_actual, Producto.unidad_medida)
        .filter(Producto.estado == "activo", Producto.costo_total > 0)
        .order_by(Producto.costo_total.desc())
        .limit(7)
        .all()
    )
    por_centro_costo = (
        db.query(Movimiento.centro_costo, func.sum(DetalleMovimiento.costo_total))
        .join(DetalleMovimiento)
        .filter(Movimiento.tipo_movimiento == "salida", Movimiento.estado == "activo", Movimiento.centro_costo.isnot(None))
        .group_by(Movimiento.centro_costo)
        .order_by(func.sum(DetalleMovimiento.costo_total).desc())
        .limit(6)
        .all()
    )
    return {
        "top_productos": [{"nombre": p[0], "valor_usd": round(p[1], 2), "stock": p[2], "umb": p[3]} for p in top_productos],
        "centros_costo": [{"area": c[0], "total_usd": round(c[1], 2)} for c in por_centro_costo if c[0]]
    }
