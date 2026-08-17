from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text, Boolean
from sqlalchemy.orm import relationship
from .database import Base

class Usuario(Base):
    __tablename__ = "usuarios"
    id = Column(Integer, primary_key=True, index=True)
    nombre_usuario = Column(String(50), unique=True, index=True, nullable=False)
    nombre_completo = Column(String(100), nullable=False)
    correo = Column(String(100), unique=True, index=True, nullable=True)
    contrasena_hash = Column(String(255), nullable=False)
    rol = Column(String(20), default="almacenero") # admin, supervisor, almacenero
    activo = Column(Boolean, default=True)
    fecha_creacion = Column(DateTime, default=datetime.utcnow)

class Categoria(Base):
    __tablename__ = "categorias"
    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(100), unique=True, index=True, nullable=False)
    descripcion = Column(String(255), nullable=True)
    activo = Column(Boolean, default=True)
    fecha_creacion = Column(DateTime, default=datetime.utcnow)
    productos = relationship("Producto", back_populates="categoria_rel")

class Proveedor(Base):
    __tablename__ = "proveedores"
    id = Column(Integer, primary_key=True, index=True)
    documento_fiscal = Column(String(50), unique=True, index=True, nullable=True) # RIF / NIT / RFC
    razon_social = Column(String(200), index=True, nullable=False)
    nombre_comercial = Column(String(200), nullable=True)
    telefono = Column(String(50), nullable=True)
    correo = Column(String(100), nullable=True)
    direccion = Column(Text, nullable=True)
    persona_contacto = Column(String(100), nullable=True)
    activo = Column(Boolean, default=True)
    fecha_creacion = Column(DateTime, default=datetime.utcnow)
    movimientos = relationship("Movimiento", back_populates="proveedor_rel")

class CentroCosto(Base):
    __tablename__ = "centros_costo"
    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(100), unique=True, nullable=False)
    descripcion = Column(String(255), nullable=True)
    activo = Column(Boolean, default=True)

class Producto(Base):
    __tablename__ = "productos"
    id = Column(Integer, primary_key=True, index=True) # ID / SKU del Excel
    nombre = Column(String(200), index=True, nullable=False)
    id_categoria = Column(Integer, ForeignKey("categorias.id"), nullable=True)
    categoria = Column(String(100), index=True, nullable=True) # Texto de respaldo
    unidad_medida = Column(String(50), nullable=False) # UMB: KILOGRAMOS, LITROS, UNIDAD, PAR...
    stock_minimo = Column(Float, default=0.0)
    stock_actual = Column(Float, default=0.0)
    costo_unitario_promedio = Column(Float, default=0.0) # PMP ($ USD)
    costo_total = Column(Float, default=0.0) # stock_actual * costo_unitario_promedio
    estado = Column(String(20), default="activo") # activo / inactivo
    contador_quiebres = Column(Integer, default=0) # Veces que el stock cayó a 0
    fecha_creacion = Column(DateTime, default=datetime.utcnow)
    fecha_actualizacion = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    categoria_rel = relationship("Categoria", back_populates="productos")
    detalles = relationship("DetalleMovimiento", back_populates="producto")

class Movimiento(Base):
    __tablename__ = "movimientos"
    id = Column(Integer, primary_key=True, index=True)
    numero_movimiento = Column(Integer, index=True, nullable=True) # Nro correlativo interno
    tipo_movimiento = Column(String(20), nullable=False) # entrada / salida / carga_inicial
    
    # Referencia a Documentos Físicos / Digitales (Nota de Entrega, Factura, Guía)
    tipo_documento = Column(String(50), default="nota_entrega") # nota_entrega, factura, guia_despacho, orden_compra, vale_interno
    numero_documento = Column(String(100), index=True, nullable=True) # N° de Nota de Entrega o Factura (ej: NE-000178, FAC-12231)
    archivo_anexo = Column(String(255), nullable=True) # Nombre o enlace del PDF/foto adjunta de la nota de entrega
    
    id_proveedor = Column(Integer, ForeignKey("proveedores.id"), nullable=True) # Proveedor en caso de entrada/compra
    centro_costo = Column(String(100), nullable=True) # Área o máquina destino en caso de salida
    receptor_solicitante = Column(String(100), nullable=True) # Persona que recibe o firma la entrega (ej: Supervisor Sosa, Cleibert)
    registrado_por = Column(String(100), nullable=True) # Almacenero que carga al sistema
    estado = Column(String(20), default="activo") # activo / anulado
    motivo_anulacion = Column(Text, nullable=True)
    notas = Column(Text, nullable=True)
    fecha_registro = Column(DateTime, default=datetime.utcnow)
    
    proveedor_rel = relationship("Proveedor", back_populates="movimientos")
    detalles = relationship("DetalleMovimiento", back_populates="movimiento", cascade="all, delete-orphan")

class DetalleMovimiento(Base):
    __tablename__ = "detalle_movimientos"
    id = Column(Integer, primary_key=True, index=True)
    id_movimiento = Column(Integer, ForeignKey("movimientos.id"), nullable=False)
    id_producto = Column(Integer, ForeignKey("productos.id"), nullable=False)
    cantidad = Column(Float, nullable=False)
    costo_unitario = Column(Float, nullable=False)
    costo_total = Column(Float, nullable=False)
    notas = Column(String(255), nullable=True)
    movimiento = relationship("Movimiento", back_populates="detalles")
    producto = relationship("Producto", back_populates="detalles")
