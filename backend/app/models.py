from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text, Boolean, Numeric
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
    productos = relationship("Producto", back_populates="categoria")

class UnidadMedida(Base):
    __tablename__ = "unidades_medida"
    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(50), unique=True, index=True, nullable=False) # KILOGRAMO, LITRO, UNIDAD...
    abreviatura = Column(String(10), unique=True, index=True, nullable=False) # KG, LTS, UND, MTS, PAR...
    activo = Column(Boolean, default=True)
    productos = relationship("Producto", back_populates="unidad_medida")

class Proveedor(Base):
    __tablename__ = "proveedores"
    id = Column(Integer, primary_key=True, index=True)
    documento_fiscal = Column(String(50), unique=True, index=True, nullable=True) # RIF / NIT
    razon_social = Column(String(200), index=True, nullable=False)
    nombre_comercial = Column(String(200), nullable=True)
    telefono = Column(String(50), nullable=True)
    correo = Column(String(100), nullable=True)
    direccion = Column(Text, nullable=True)
    persona_contacto = Column(String(100), nullable=True)
    activo = Column(Boolean, default=True)
    fecha_creacion = Column(DateTime, default=datetime.utcnow)
    entradas = relationship("Entrada", back_populates="proveedor")

class CentroCosto(Base):
    __tablename__ = "centros_costo"
    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(100), unique=True, nullable=False) # Planta Cleibert, Jumbo 325...
    descripcion = Column(String(255), nullable=True)
    activo = Column(Boolean, default=True)
    personal = relationship("PersonalAutorizado", back_populates="centro_costo")
    salidas = relationship("Salida", back_populates="centro_costo")

class PersonalAutorizado(Base):
    __tablename__ = "personal_autorizado"
    id = Column(Integer, primary_key=True, index=True)
    cedula = Column(String(30), unique=True, index=True, nullable=False)
    nombre_completo = Column(String(150), index=True, nullable=False)
    cargo = Column(String(100), nullable=False) # Supervisor, Mecánico, Perforista...
    id_centro_costo = Column(Integer, ForeignKey("centros_costo.id"), nullable=True)
    activo = Column(Boolean, default=True)
    fecha_creacion = Column(DateTime, default=datetime.utcnow)
    centro_costo = relationship("CentroCosto", back_populates="personal")
    salidas = relationship("Salida", back_populates="personal_autorizado")

class Producto(Base):
    __tablename__ = "productos"
    id = Column(Integer, primary_key=True, index=True) # SKU del Excel
    nombre = Column(String(200), index=True, nullable=False)
    id_categoria = Column(Integer, ForeignKey("categorias.id"), nullable=True)
    id_unidad_medida = Column(Integer, ForeignKey("unidades_medida.id"), nullable=True)
    descripcion = Column(String(255), nullable=True)
    estado = Column(String(20), default="activo") # activo / inactivo
    fecha_creacion = Column(DateTime, default=datetime.utcnow)
    fecha_actualizacion = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    categoria = relationship("Categoria", back_populates="productos")
    unidad_medida = relationship("UnidadMedida", back_populates="productos")
    inventario = relationship("Inventario", back_populates="producto", uselist=False, cascade="all, delete-orphan")
    detalles_entrada = relationship("DetalleEntrada", back_populates="producto")
    detalles_salida = relationship("DetalleSalida", back_populates="producto")

class Inventario(Base):
    __tablename__ = "inventario"
    id = Column(Integer, primary_key=True, index=True)
    id_producto = Column(Integer, ForeignKey("productos.id"), unique=True, nullable=False)
    stock_minimo = Column(Float, default=0.0)
    stock_actual = Column(Float, default=0.0)
    costo_unitario_promedio = Column(Float, default=0.0) # PMP ($ USD)
    costo_total = Column(Float, default=0.0) # stock_actual * costo_unitario_promedio
    contador_quiebres = Column(Integer, default=0)
    fecha_actualizacion = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    producto = relationship("Producto", back_populates="inventario")

class Entrada(Base):
    __tablename__ = "entradas"
    id = Column(Integer, primary_key=True, index=True)
    numero_entrada = Column(String(50), unique=True, index=True, nullable=False) # ENT-2026-0001
    fecha = Column(DateTime, default=datetime.utcnow)
    id_proveedor = Column(Integer, ForeignKey("proveedores.id"), nullable=True)
    numero_nota_entrega = Column(String(100), index=True, nullable=True) # Referencia física / Factura
    tipo_entrada = Column(String(30), default="inventario") # inventario / carga_directa
    id_centro_costo_destino = Column(Integer, ForeignKey("centros_costo.id"), nullable=True) # Para carga directa
    id_personal_recibe = Column(Integer, ForeignKey("personal_autorizado.id"), nullable=True) # Para carga directa
    archivo_anexo = Column(String(255), nullable=True) # PDF/Foto de la nota de entrega
    registrado_por = Column(String(100), nullable=True)
    estado = Column(String(20), default="activo") # activo / anulado
    motivo_anulacion = Column(Text, nullable=True)
    observaciones = Column(Text, nullable=True)

    proveedor = relationship("Proveedor", back_populates="entradas")
    centro_costo_destino = relationship("CentroCosto", foreign_keys=[id_centro_costo_destino])
    personal_recibe = relationship("PersonalAutorizado", foreign_keys=[id_personal_recibe])
    detalles = relationship("DetalleEntrada", back_populates="entrada", cascade="all, delete-orphan")

class DetalleEntrada(Base):
    __tablename__ = "detalle_entradas"
    id = Column(Integer, primary_key=True, index=True)
    id_entrada = Column(Integer, ForeignKey("entradas.id"), nullable=False)
    id_producto = Column(Integer, ForeignKey("productos.id"), nullable=False)
    cantidad = Column(Float, nullable=False)
    costo_unitario = Column(Float, nullable=False)
    costo_total = Column(Float, nullable=False)
    notas = Column(String(255), nullable=True)

    entrada = relationship("Entrada", back_populates="detalles")
    producto = relationship("Producto", back_populates="detalles_entrada")

class Salida(Base):
    __tablename__ = "salidas"
    id = Column(Integer, primary_key=True, index=True)
    numero_salida = Column(String(50), unique=True, index=True, nullable=False) # SAL-2026-0001
    fecha = Column(DateTime, default=datetime.utcnow)
    id_centro_costo = Column(Integer, ForeignKey("centros_costo.id"), nullable=False)
    id_personal_autorizado = Column(Integer, ForeignKey("personal_autorizado.id"), nullable=False)
    tipo_salida = Column(String(30), default="inventario") # inventario / carga_directa
    registrado_por = Column(String(100), nullable=True)
    estado = Column(String(20), default="activo") # activo / anulado
    motivo_anulacion = Column(Text, nullable=True)
    observaciones = Column(Text, nullable=True)

    centro_costo = relationship("CentroCosto", back_populates="salidas")
    personal_autorizado = relationship("PersonalAutorizado", back_populates="salidas")
    detalles = relationship("DetalleSalida", back_populates="salida", cascade="all, delete-orphan")

class DetalleSalida(Base):
    __tablename__ = "detalle_salidas"
    id = Column(Integer, primary_key=True, index=True)
    id_salida = Column(Integer, ForeignKey("salidas.id"), nullable=False)
    id_producto = Column(Integer, ForeignKey("productos.id"), nullable=False)
    cantidad = Column(Float, nullable=False)
    costo_unitario = Column(Float, nullable=False) # Snapshot PMP en el momento del despacho
    costo_total = Column(Float, nullable=False)
    notas = Column(String(255), nullable=True)

    salida = relationship("Salida", back_populates="detalles")
    producto = relationship("Producto", back_populates="detalles_salida")
