from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel

# Usuario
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

# Categoria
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
    class Config:
        from_attributes = True

# Unidad de Medida
class UnidadMedidaBase(BaseModel):
    nombre: str
    abreviatura: str
    activo: bool = True

class UnidadMedidaCreate(UnidadMedidaBase):
    pass

class UnidadMedidaUpdate(BaseModel):
    nombre: Optional[str] = None
    abreviatura: Optional[str] = None
    activo: Optional[bool] = None

class UnidadMedidaResponse(UnidadMedidaBase):
    id: int
    class Config:
        from_attributes = True

# Centro de Costo
class CentroCostoBase(BaseModel):
    nombre: str
    descripcion: Optional[str] = None
    activo: bool = True

class CentroCostoCreate(CentroCostoBase):
    pass

class CentroCostoUpdate(BaseModel):
    nombre: Optional[str] = None
    descripcion: Optional[str] = None
    activo: Optional[bool] = None

class CentroCostoResponse(CentroCostoBase):
    id: int
    class Config:
        from_attributes = True

# Personal Autorizado
class PersonalAutorizadoBase(BaseModel):
    cedula: str
    nombre_completo: str
    cargo: str
    id_centro_costo: Optional[int] = None
    activo: bool = True

class PersonalAutorizadoCreate(PersonalAutorizadoBase):
    pass

class PersonalAutorizadoUpdate(BaseModel):
    cedula: Optional[str] = None
    nombre_completo: Optional[str] = None
    cargo: Optional[str] = None
    id_centro_costo: Optional[int] = None
    activo: Optional[bool] = None

class PersonalAutorizadoResponse(PersonalAutorizadoBase):
    id: int
    nombre_centro_costo: Optional[str] = None
    class Config:
        from_attributes = True

# Proveedor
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
    class Config:
        from_attributes = True

# Producto & Inventario
class ProductoBase(BaseModel):
    nombre: str
    id_categoria: Optional[int] = None
    id_unidad_medida: Optional[int] = None
    descripcion: Optional[str] = None
    estado: str = "activo"

class ProductoCreate(ProductoBase):
    id: Optional[int] = None
    stock_minimo: float = 0.0
    stock_inicial: float = 0.0
    costo_unitario_inicial: float = 0.0

class ProductoUpdate(BaseModel):
    nombre: Optional[str] = None
    id_categoria: Optional[int] = None
    id_unidad_medida: Optional[int] = None
    descripcion: Optional[str] = None
    stock_minimo: Optional[float] = None
    estado: Optional[str] = None

class InventarioResponse(BaseModel):
    stock_minimo: float
    stock_actual: float
    costo_unitario_promedio: float
    costo_total: float
    contador_quiebres: int
    fecha_actualizacion: datetime
    class Config:
        from_attributes = True

class ProductoResponse(ProductoBase):
    id: int
    nombre_categoria: Optional[str] = None
    unidad_medida_abreviatura: Optional[str] = None
    unidad_medida_nombre: Optional[str] = None
    inventario: Optional[InventarioResponse] = None
    class Config:
        from_attributes = True

# Detalles de Entrada
class DetalleEntradaCreate(BaseModel):
    id_producto: int
    cantidad: float
    costo_total: Optional[float] = None
    costo_unitario: Optional[float] = None
    notas: Optional[str] = None

class DetalleEntradaResponse(BaseModel):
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

# Entrada
class EntradaCreate(BaseModel):
    id_proveedor: Optional[int] = None
    numero_nota_entrega: Optional[str] = None
    tipo_entrada: str = "inventario" # inventario / carga_directa
    id_centro_costo_destino: Optional[int] = None
    id_personal_recibe: Optional[int] = None
    archivo_anexo: Optional[str] = None
    observaciones: Optional[str] = None
    detalles: List[DetalleEntradaCreate]

class EntradaResponse(BaseModel):
    id: int
    numero_entrada: str
    fecha: datetime
    id_proveedor: Optional[int] = None
    nombre_proveedor: Optional[str] = None
    numero_nota_entrega: Optional[str] = None
    tipo_entrada: str
    id_centro_costo_destino: Optional[int] = None
    nombre_centro_costo_destino: Optional[str] = None
    id_personal_recibe: Optional[int] = None
    nombre_personal_recibe: Optional[str] = None
    archivo_anexo: Optional[str] = None
    registrado_por: Optional[str] = None
    estado: str
    motivo_anulacion: Optional[str] = None
    observaciones: Optional[str] = None
    detalles: List[DetalleEntradaResponse] = []
    class Config:
        from_attributes = True

# Detalles de Salida
class DetalleSalidaCreate(BaseModel):
    id_producto: int
    cantidad: float
    notas: Optional[str] = None

class DetalleSalidaResponse(BaseModel):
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

# Salida
class SalidaCreate(BaseModel):
    id_centro_costo: int
    id_personal_autorizado: int
    tipo_salida: str = "inventario"
    observaciones: Optional[str] = None
    detalles: List[DetalleSalidaCreate]

class SalidaResponse(BaseModel):
    id: int
    numero_salida: str
    fecha: datetime
    id_centro_costo: int
    nombre_centro_costo: Optional[str] = None
    id_personal_autorizado: int
    nombre_personal_autorizado: Optional[str] = None
    cargo_personal_autorizado: Optional[str] = None
    tipo_salida: str
    registrado_por: Optional[str] = None
    estado: str
    motivo_anulacion: Optional[str] = None
    observaciones: Optional[str] = None
    detalles: List[DetalleSalidaResponse] = []
    class Config:
        from_attributes = True

class AnulacionRequest(BaseModel):
    motivo_anulacion: str

class TopMaterialValor(BaseModel):
    nombre: str
    stock: float
    umb: str
    pmp: float
    valor_total: float

class EstadisticasDashboard(BaseModel):
    total_productos: int
    productos_con_stock: int
    total_categorias: int
    total_proveedores: int
    total_personal_autorizado: int
    total_centros_costo: int
    valor_total_inventario_usd: float
    alertas_stock_minimo: int
    total_quiebres_stock: int
    entradas_mes_cantidad: float
    entradas_mes_valor: float
    salidas_mes_cantidad: float
    salidas_mes_valor: float
    top_materiales_valor: List[TopMaterialValor] = []

