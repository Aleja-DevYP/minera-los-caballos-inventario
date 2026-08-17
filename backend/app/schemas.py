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

# Esquemas de Categoria
class CategoriaBase(BaseModel):
    nombre: str
    descripcion: Optional[str] = None
    activo: bool = True

class CategoriaCreate(CategoriaBase):
    pass

class CategoriaUpdate(BaseModel):
    nombre: Optional[str] = None
    descripcion: Optional[str] = None
    activo: Optional[bool] = None

class CategoriaResponse(CategoriaBase):
    id: int
    fecha_creacion: datetime
    total_productos: Optional[int] = 0
    class Config:
        from_attributes = True

# Esquemas de Proveedor
class ProveedorBase(BaseModel):
    razon_social: str
    documento_fiscal: Optional[str] = None
    nombre_comercial: Optional[str] = None
    telefono: Optional[str] = None
    correo: Optional[str] = None
    direccion: Optional[str] = None
    persona_contacto: Optional[str] = None
    activo: bool = True

class ProveedorCreate(ProveedorBase):
    pass

class ProveedorUpdate(BaseModel):
    razon_social: Optional[str] = None
    documento_fiscal: Optional[str] = None
    nombre_comercial: Optional[str] = None
    telefono: Optional[str] = None
    correo: Optional[str] = None
    direccion: Optional[str] = None
    persona_contacto: Optional[str] = None
    activo: Optional[bool] = None

class ProveedorResponse(ProveedorBase):
    id: int
    fecha_creacion: datetime
    class Config:
        from_attributes = True

# Esquemas de Producto
class ProductoBase(BaseModel):
    nombre: str
    id_categoria: Optional[int] = None
    categoria: Optional[str] = None
    unidad_medida: str
    stock_minimo: float = 0.0

class ProductoCreate(ProductoBase):
    id: Optional[int] = None

class ProductoUpdate(BaseModel):
    nombre: Optional[str] = None
    id_categoria: Optional[int] = None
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
    nombre_categoria: Optional[str] = None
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

# Esquemas de Movimiento (con Nota de Entrega)
class MovimientoCreate(BaseModel):
    tipo_movimiento: str # entrada / salida / carga_inicial
    tipo_documento: Optional[str] = "nota_entrega" # nota_entrega, factura, guia_despacho, vale_interno
    numero_documento: Optional[str] = None # Serial de la Nota de Entrega / Factura (ej: NE-000178)
    archivo_anexo: Optional[str] = None # Enlace o nombre de archivo de la nota física escaneada
    id_proveedor: Optional[int] = None
    centro_costo: Optional[str] = None
    receptor_solicitante: Optional[str] = None # Quien recibe o firma la entrega
    notas: Optional[str] = None
    detalles: List[DetalleMovimientoCreate]

class MovimientoAnular(BaseModel):
    motivo_anulacion: str

class MovimientoResponse(BaseModel):
    id: int
    numero_movimiento: Optional[int] = None
    tipo_movimiento: str
    tipo_documento: Optional[str] = None
    numero_documento: Optional[str] = None
    archivo_anexo: Optional[str] = None
    id_proveedor: Optional[int] = None
    nombre_proveedor: Optional[str] = None
    centro_costo: Optional[str] = None
    receptor_solicitante: Optional[str] = None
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
    total_categorias: int
    total_proveedores: int
    valor_total_inventario_usd: float
    alertas_stock_minimo: int
    total_quiebres_stock: int
    entradas_mes_cantidad: float
    entradas_mes_valor: float
    salidas_mes_cantidad: float
    salidas_mes_valor: float
