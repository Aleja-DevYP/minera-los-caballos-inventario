from datetime import datetime
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from ..database import get_db
from ..models import Producto, Inventario, Entrada, DetalleEntrada, Salida, DetalleSalida, Categoria, Proveedor, CentroCosto, PersonalAutorizado, UnidadMedida
from ..schemas import EstadisticasDashboard, TopMaterialValor

router = APIRouter(prefix="/api/dashboard", tags=["Dashboard"])

@router.get("/stats", response_model=EstadisticasDashboard)
def obtener_estadisticas(db: Session = Depends(get_db)):
    tot_prod = db.query(Producto).count()
    con_stock = db.query(Inventario).filter(Inventario.stock_actual > 0).count()
    tot_cat = db.query(Categoria).filter(Categoria.activo == True).count()
    tot_prov = db.query(Proveedor).filter(Proveedor.activo == True).count()
    tot_pers = db.query(PersonalAutorizado).filter(PersonalAutorizado.activo == True).count()
    tot_cc = db.query(CentroCosto).filter(CentroCosto.activo == True).count()
    val_inv = db.query(func.sum(Inventario.costo_total)).scalar() or 0.0
    stk_bajo = db.query(Inventario).filter(Inventario.stock_actual <= Inventario.stock_minimo).count()
    quiebres = db.query(func.sum(Inventario.contador_quiebres)).scalar() or 0
    
    now = datetime.utcnow()
    primer_dia = datetime(now.year, now.month, 1)
    
    ent_mes = (
        db.query(func.sum(DetalleEntrada.cantidad), func.sum(DetalleEntrada.costo_total))
        .join(Entrada)
        .filter(Entrada.estado == "activo", Entrada.fecha >= primer_dia)
        .first()
    )
    sal_mes = (
        db.query(func.sum(DetalleSalida.cantidad), func.sum(DetalleSalida.costo_total))
        .join(Salida)
        .filter(Salida.estado == "activo", Salida.fecha >= primer_dia)
        .first()
    )

    # Top 5 materiales en vivo de mayor valor monetario
    top_rows = (
        db.query(
            Producto.nombre,
            Inventario.stock_actual,
            UnidadMedida.abreviatura,
            Inventario.costo_unitario_promedio,
            Inventario.costo_total
        )
        .join(Inventario, Producto.id == Inventario.id_producto)
        .outerjoin(UnidadMedida, Producto.id_unidad_medida == UnidadMedida.id)
        .order_by(Inventario.costo_total.desc())
        .limit(5)
        .all()
    )

    top_materials = [
        TopMaterialValor(
            nombre=str(r[0]),
            stock=round(float(r[1] or 0.0), 2),
            umb=str(r[2] or "UND"),
            pmp=round(float(r[3] or 0.0), 2),
            valor_total=round(float(r[4] or 0.0), 2)
        )
        for r in top_rows
    ]
    
    return EstadisticasDashboard(
        total_productos=tot_prod,
        productos_con_stock=con_stock,
        total_categorias=tot_cat,
        total_proveedores=tot_prov,
        total_personal_autorizado=tot_pers,
        total_centros_costo=tot_cc,
        valor_total_inventario_usd=round(val_inv, 2),
        alertas_stock_minimo=stk_bajo,
        total_quiebres_stock=int(quiebres),
        entradas_mes_cantidad=round(ent_mes[0] or 0.0, 2),
        entradas_mes_valor=round(ent_mes[1] or 0.0, 2),
        salidas_mes_cantidad=round(sal_mes[0] or 0.0, 2),
        salidas_mes_valor=round(sal_mes[1] or 0.0, 2),
        top_materiales_valor=top_materials
    )
