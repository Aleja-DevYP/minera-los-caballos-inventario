-- =========================================================================
-- SISTEMA DE GESTIÓN DE INVENTARIO Y ALMACÉN - MINERA LOS CABALLOS
-- Modelo Entidad-Relación Refinado (11 Tablas Relacionales)
-- Elaborado por: Ing. Carlos Zorrilla
-- =========================================================================

-- 1. LIMPIEZA TOTAL PREVIA
DROP TABLE IF EXISTS detalle_salidas CASCADE;
DROP TABLE IF EXISTS salidas CASCADE;
DROP TABLE IF EXISTS detalle_entradas CASCADE;
DROP TABLE IF EXISTS entradas CASCADE;
DROP TABLE IF EXISTS inventario CASCADE;
DROP TABLE IF EXISTS productos CASCADE;
DROP TABLE IF EXISTS personal_autorizado CASCADE;
DROP TABLE IF EXISTS centros_costo CASCADE;
DROP TABLE IF EXISTS proveedores CASCADE;
DROP TABLE IF EXISTS unidades_medida CASCADE;
DROP TABLE IF EXISTS categorias CASCADE;
DROP TABLE IF EXISTS usuarios CASCADE;

-- 2. CREACIÓN DE TABLAS MAESTRAS Y OPERATIVAS

CREATE TABLE usuarios (
    id SERIAL PRIMARY KEY,
    nombre_usuario VARCHAR(50) UNIQUE NOT NULL,
    nombre_completo VARCHAR(100) NOT NULL,
    correo VARCHAR(100) UNIQUE,
    contrasena_hash VARCHAR(255) NOT NULL,
    rol VARCHAR(20) DEFAULT 'almacenero',
    activo BOOLEAN DEFAULT TRUE,
    fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE categorias (
    id SERIAL PRIMARY KEY,
    nombre VARCHAR(100) UNIQUE NOT NULL,
    descripcion VARCHAR(255),
    activo BOOLEAN DEFAULT TRUE,
    fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE unidades_medida (
    id SERIAL PRIMARY KEY,
    nombre VARCHAR(50) UNIQUE NOT NULL,
    abreviatura VARCHAR(10) UNIQUE NOT NULL,
    activo BOOLEAN DEFAULT TRUE
);

CREATE TABLE proveedores (
    id SERIAL PRIMARY KEY,
    documento_fiscal VARCHAR(50) UNIQUE,
    razon_social VARCHAR(200) NOT NULL,
    nombre_comercial VARCHAR(200),
    telefono VARCHAR(50),
    correo VARCHAR(100),
    direccion TEXT,
    persona_contacto VARCHAR(100),
    activo BOOLEAN DEFAULT TRUE,
    fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE centros_costo (
    id SERIAL PRIMARY KEY,
    nombre VARCHAR(100) UNIQUE NOT NULL,
    descripcion VARCHAR(255),
    activo BOOLEAN DEFAULT TRUE
);

CREATE TABLE personal_autorizado (
    id SERIAL PRIMARY KEY,
    cedula VARCHAR(30) UNIQUE NOT NULL,
    nombre_completo VARCHAR(150) NOT NULL,
    cargo VARCHAR(100) NOT NULL,
    id_centro_costo INT REFERENCES centros_costo(id) ON DELETE SET NULL,
    activo BOOLEAN DEFAULT TRUE,
    fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE productos (
    id SERIAL PRIMARY KEY,
    nombre VARCHAR(200) NOT NULL,
    id_categoria INT REFERENCES categorias(id) ON DELETE SET NULL,
    id_unidad_medida INT REFERENCES unidades_medida(id) ON DELETE SET NULL,
    descripcion VARCHAR(255),
    estado VARCHAR(20) DEFAULT 'activo',
    fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    fecha_actualizacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE inventario (
    id SERIAL PRIMARY KEY,
    id_producto INT UNIQUE NOT NULL REFERENCES productos(id) ON DELETE CASCADE,
    stock_minimo NUMERIC(12, 2) DEFAULT 0.0,
    stock_actual NUMERIC(12, 2) DEFAULT 0.0,
    costo_unitario_promedio NUMERIC(12, 4) DEFAULT 0.0,
    costo_total NUMERIC(14, 2) DEFAULT 0.0,
    contador_quiebres INT DEFAULT 0,
    fecha_actualizacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE entradas (
    id SERIAL PRIMARY KEY,
    numero_entrada VARCHAR(50) UNIQUE NOT NULL,
    fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    id_proveedor INT REFERENCES proveedores(id) ON DELETE SET NULL,
    numero_nota_entrega VARCHAR(100),
    tipo_entrada VARCHAR(30) DEFAULT 'inventario',
    id_centro_costo_destino INT REFERENCES centros_costo(id) ON DELETE SET NULL,
    id_personal_recibe INT REFERENCES personal_autorizado(id) ON DELETE SET NULL,
    archivo_anexo VARCHAR(255),
    registrado_por VARCHAR(100),
    estado VARCHAR(20) DEFAULT 'activo',
    motivo_anulacion TEXT,
    observaciones TEXT
);

CREATE TABLE detalle_entradas (
    id SERIAL PRIMARY KEY,
    id_entrada INT NOT NULL REFERENCES entradas(id) ON DELETE CASCADE,
    id_producto INT NOT NULL REFERENCES productos(id) ON DELETE RESTRICT,
    cantidad NUMERIC(12, 2) NOT NULL,
    costo_unitario NUMERIC(12, 4) NOT NULL,
    costo_total NUMERIC(14, 2) NOT NULL,
    notas VARCHAR(255)
);

CREATE TABLE salidas (
    id SERIAL PRIMARY KEY,
    numero_salida VARCHAR(50) UNIQUE NOT NULL,
    fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    id_centro_costo INT NOT NULL REFERENCES centros_costo(id) ON DELETE RESTRICT,
    id_personal_autorizado INT NOT NULL REFERENCES personal_autorizado(id) ON DELETE RESTRICT,
    tipo_salida VARCHAR(30) DEFAULT 'inventario',
    registrado_por VARCHAR(100),
    estado VARCHAR(20) DEFAULT 'activo',
    motivo_anulacion TEXT,
    observaciones TEXT
);

CREATE TABLE detalle_salidas (
    id SERIAL PRIMARY KEY,
    id_salida INT NOT NULL REFERENCES salidas(id) ON DELETE CASCADE,
    id_producto INT NOT NULL REFERENCES productos(id) ON DELETE RESTRICT,
    cantidad NUMERIC(12, 2) NOT NULL,
    costo_unitario NUMERIC(12, 4) NOT NULL,
    costo_total NUMERIC(14, 2) NOT NULL,
    notas VARCHAR(255)
);

-- 3. DATOS SEMILLA INICIALES PRECARGADOS

-- Administrador
INSERT INTO usuarios (nombre_usuario, nombre_completo, correo, contrasena_hash, rol, activo)
VALUES ('admin', 'Ing. Carlos Zorrilla', 'carlos.zorrilla@mineraloscaballos.com', '$2b$12$EixZaYVK1fsbw1ZfbX3OXePaWxn96p36WQoeG6Lruj3vjPGga31lW', 'admin', TRUE);

-- Unidades de Medida
INSERT INTO unidades_medida (nombre, abreviatura) VALUES
('KILOGRAMO', 'KG'),
('LITRO', 'LTS'),
('UNIDAD', 'UND'),
('METRO', 'MTS'),
('PAR', 'PAR'),
('SACO', 'SC'),
('TAMBOR', 'TMB'),
('PAQUETE', 'PQT'),
('ROLLO', 'RLL'),
('CAJA', 'CJ');

-- Categorías
INSERT INTO categorias (nombre, descripcion) VALUES
('INSUMOS PRODUCTIVOS', 'Reactivos y quimicos de lixiviacion (Cianuro, Cal, Acidos, Borax)'),
('EQUIPOS DE PROTECCION PERSONAL', 'EPP, mascarillas KN95, protectores auditivos, guantes'),
('REPUESTOS MECANICOS', 'Rodamientos, correas, bandas, niples, pernos, valvulas'),
('COMBUSTIBLES Y LUBRICANTES', 'Gasoil, aceites hidraulicos, grasas de alta temperatura'),
('HERRAMIENTAS Y FERRETERIA', 'Discos de corte, llaves, tornilleria, cadenas, electrodos'),
('MATERIALES DE OPERACION', 'Sacos mineros, bolsas de muestreo, empaques, precintos'),
('LABORATORIO Y ENSAYE', 'Reactivos de analisis, crisoles, copelas, flux');

-- Centros de Costo / Áreas
INSERT INTO centros_costo (nombre, descripcion) VALUES
('Planta Cleibert', 'Area de procesamiento y trituracion de mineral'),
('Planta Supervisor Sosa', 'Supervision de planta y lixiviacion'),
('Serv. Generales', 'Mantenimiento, taller e infraestructura general'),
('Jumbo 325', 'Maquinaria pesada de perforacion subterranea'),
('Laboratorio', 'Laboratorio quimico y ensaye de muestras'),
('Transporte de Personal', 'Flota de autobuses y logistica'),
('Camion de Almaz', 'Camiones de volteo y acarreo de mineral'),
('Mina Subterranea', 'Frente de avance y extraccion de galerias');

-- Personal Autorizado
INSERT INTO personal_autorizado (cedula, nombre_completo, cargo, id_centro_costo) VALUES
('V-15420111', 'Cleibert Salazar', 'Jefe de Planta de Trituracion', 1),
('V-18920444', 'Supervisor Sosa', 'Supervisor de Turno Lixiviacion', 2),
('V-14222333', 'Juan Perez', 'Mecanico Jefe de Taller', 3),
('V-20111222', 'Marcos Rivas', 'Operador Principal Jumbo 325', 4),
('V-17888999', 'Lcda. Yelitza Gomez', 'Jefa de Laboratorio Quimico', 5);

-- Proveedores
INSERT INTO proveedores (documento_fiscal, razon_social, nombre_comercial, telefono, correo, direccion, persona_contacto) VALUES
('J-30123456-7', 'QUIMICOS INDUSTRIALES DEL SUR C.A.', 'QUIMISUR', '0414-1234567', 'ventas@quimisur.com', 'Zona Industrial El Callao', 'Ing. Roberto Salazar'),
('J-30987654-1', 'DISTRIBUIDORA DE COMBUSTIBLES Y LUBRICANTES GUAYANA', 'DISCOM GUAYANA', '0424-7654321', 'contacto@discomguayana.com', 'Av. Principal Guasipati', 'Lic. Mariana Blanco'),
('J-40112233-4', 'FERRETERIA Y SUMINISTROS MINEROS EL DORADO C.A.', 'SUMINISTROS EL DORADO', '0412-5558899', 'ventas@suministroseldorado.com', 'El Dorado, Edo. Bolivar', 'Carlos Mendez'),
('J-40556677-8', 'SEGURIDAD INDUSTRIAL Y EPP DE VENEZUELA', 'SEGINPRO', '0416-3332211', 'pedidos@seginpro.com', 'Puerto Ordaz', 'Elena Gomez');
