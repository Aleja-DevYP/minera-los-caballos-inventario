from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel

# Esquemas de Usuario
class UsuarioBase(BaseModel):
    nombre_usuario: str
    nombre_completo: str
    correo: Optional[str] = None
    rol: str = "almacenero"

class UsuarioCreate(UsuarioBase):
    contrasena: str

class UsuarioResponse(UsuarioBase):
    id: int
    activo: bool
    fecha_creacion: datetime
    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str
    usuario: UsuarioResponse

class TokenData(BaseModel):
    nombre_usuario: Optional[str] = None

# Esquemas de Producto
class ProductoBase(BaseModel):
    nombre: str
    categoria: Optional[str] = None
    unidad_medida: str
    stock_minimo: float = 0.0

class ProductoCreate(ProductoBase):
    id: Optional[int] = None

class ProductoUpdate(BaseModel):
    nombre: Optional[str] = None
    categoria: Optional[str] = None
    unidad_medida: Optional[str] = None
    stock_minimo: Optional[float] = None
    estado: Optional[str] = None

class ProductoResponse(ProductoBase):
    id: int
    stock_actual: float
    costo_unitario_promedio: float
    costo_total: float
    estado: str
    contador_quiebres: int
    fecha_creacion: datetime
    fecha_actualizacion: datetime
    class Config:
        from_attributes = True

# Esquemas de Detalle de Movimiento
class DetalleMovimientoCreate(BaseModel):
    id_producto: int
    cantidad: float
    costo_total: Optional[float] = None
    costo_unitario: Optional[float] = None
    notas: Optional[str] = None

class DetalleMovimientoResponse(BaseModel):
    id: int
    id_producto: int
    nombre_producto: Optional[str] = None
    unidad_medida: Optional[str] = None
    cantidad: float
    costo_unitario: float
    costo_total: float
    notas: Optional[str] = None
    class Config:
        from_attributes = True

# Esquemas de Movimiento
class MovimientoCreate(BaseModel):
    tipo_movimiento: str # entrada / salida / carga_inicial
    centro_costo: Optional[str] = None
    notas: Optional[str] = None
    detalles: List[DetalleMovimientoCreate]

class MovimientoAnular(BaseModel):
    motivo_anulacion: str

class MovimientoResponse(BaseModel):
    id: int
    numero_movimiento: Optional[int] = None
    tipo_movimiento: str
    centro_costo: Optional[str] = None
    registrado_por: Optional[str] = None
    estado: str
    motivo_anulacion: Optional[str] = None
    notas: Optional[str] = None
    fecha_registro: datetime
    detalles: List[DetalleMovimientoResponse] = []
    class Config:
        from_attributes = True

# Esquemas del Dashboard
class EstadisticasDashboard(BaseModel):
    total_productos: int
    productos_activos: int
    productos_con_stock: int
    valor_total_inventario_usd: float
    alertas_stock_minimo: int
    total_quiebres_stock: int
    entradas_mes_cantidad: float
    entradas_mes_valor: float
    salidas_mes_cantidad: float
    salidas_mes_valor: float
