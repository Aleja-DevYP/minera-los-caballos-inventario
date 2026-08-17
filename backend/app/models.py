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
    categoria = Column(String(100), index=True, nullable=True) # INSUMOS PRODUCTIVOS, EPP, REPUESTOS...
    unidad_medida = Column(String(50), nullable=False) # UMB: KILOGRAMOS, LITROS, UNIDAD, PAR...
    stock_minimo = Column(Float, default=0.0)
    stock_actual = Column(Float, default=0.0)
    costo_unitario_promedio = Column(Float, default=0.0) # PMP ($ USD)
    costo_total = Column(Float, default=0.0) # stock_actual * costo_unitario_promedio
    estado = Column(String(20), default="activo") # activo / inactivo
    contador_quiebres = Column(Integer, default=0) # Veces que el stock cayo a 0
    fecha_creacion = Column(DateTime, default=datetime.utcnow)
    fecha_actualizacion = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    detalles = relationship("DetalleMovimiento", back_populates="producto")

class Movimiento(Base):
    __tablename__ = "movimientos"

    id = Column(Integer, primary_key=True, index=True)
    numero_movimiento = Column(Integer, index=True, nullable=True) # Nro correlativo del vale
    tipo_movimiento = Column(String(20), nullable=False) # entrada / salida / carga_inicial
    centro_costo = Column(String(100), nullable=True) # Destino / Solicitante
    registrado_por = Column(String(100), nullable=True)
    estado = Column(String(20), default="activo") # activo / anulado
    motivo_anulacion = Column(Text, nullable=True)
    notas = Column(Text, nullable=True)
    fecha_registro = Column(DateTime, default=datetime.utcnow)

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
