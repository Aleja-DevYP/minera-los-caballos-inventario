-- ==========================================================
-- 1. LIMPIEZA TOTAL (Eliminar tablas previas con dependencias)
-- ==========================================================
DROP TABLE IF EXISTS detalle_movimientos CASCADE;
DROP TABLE IF EXISTS movimientos CASCADE;
DROP TABLE IF EXISTS productos CASCADE;
DROP TABLE IF EXISTS centros_costo CASCADE;
DROP TABLE IF EXISTS proveedores CASCADE;
DROP TABLE IF EXISTS categorias CASCADE;
DROP TABLE IF EXISTS usuarios CASCADE;

-- ==========================================================
-- 2. CREACIÓN DE TABLAS LIMPIAS (Sin paréntesis ni caracteres extraños)
-- ==========================================================

-- Tabla 1: usuarios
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

-- Tabla 2: categorias
CREATE TABLE categorias (
    id SERIAL PRIMARY KEY,
    nombre VARCHAR(100) UNIQUE NOT NULL,
    descripcion VARCHAR(255),
    activo BOOLEAN DEFAULT TRUE,
    fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Tabla 3: proveedores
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

-- Tabla 4: centros_costo
CREATE TABLE centros_costo (
    id SERIAL PRIMARY KEY,
    nombre VARCHAR(100) UNIQUE NOT NULL,
    descripcion VARCHAR(255),
    activo BOOLEAN DEFAULT TRUE
);

-- Tabla 5: productos
CREATE TABLE productos (
    id SERIAL PRIMARY KEY,
    nombre VARCHAR(200) NOT NULL,
    id_categoria INT REFERENCES categorias(id) ON DELETE SET NULL,
    categoria VARCHAR(100),
    unidad_medida VARCHAR(50) NOT NULL,
    stock_minimo NUMERIC(12, 2) DEFAULT 0.0,
    stock_actual NUMERIC(12, 2) DEFAULT 0.0,
    costo_unitario_promedio NUMERIC(12, 4) DEFAULT 0.0,
    costo_total NUMERIC(14, 2) DEFAULT 0.0,
    estado VARCHAR(20) DEFAULT 'activo',
    contador_quiebres INT DEFAULT 0,
    fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    fecha_actualizacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Tabla 6: movimientos
CREATE TABLE movimientos (
    id SERIAL PRIMARY KEY,
    numero_movimiento INT,
    tipo_movimiento VARCHAR(20) NOT NULL,
    tipo_documento VARCHAR(50) DEFAULT 'nota_entrega',
    numero_documento VARCHAR(100),
    archivo_anexo VARCHAR(255),
    id_proveedor INT REFERENCES proveedores(id) ON DELETE SET NULL,
    centro_costo VARCHAR(100),
    receptor_solicitante VARCHAR(100),
    registrado_por VARCHAR(100),
    estado VARCHAR(20) DEFAULT 'activo',
    motivo_anulacion TEXT,
    notas TEXT,
    fecha_registro TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Tabla 7: detalle_movimientos
CREATE TABLE detalle_movimientos (
    id SERIAL PRIMARY KEY,
    id_movimiento INT NOT NULL REFERENCES movimientos(id) ON DELETE CASCADE,
    id_producto INT NOT NULL REFERENCES productos(id) ON DELETE RESTRICT,
    cantidad NUMERIC(12, 2) NOT NULL,
    costo_unitario NUMERIC(12, 4) NOT NULL,
    costo_total NUMERIC(14, 2) NOT NULL,
    notas VARCHAR(255)
);

-- ==========================================================
-- 3. DATOS SEMILLA LIMPIOS
-- ==========================================================

INSERT INTO usuarios (nombre_usuario, nombre_completo, correo, contrasena_hash, rol, activo)
VALUES ('admin', 'Ing. Carlos Zorrilla', 'carlos.zorrilla@mineraloscaballos.com', '$2b$12$EixZaYVK1fsbw1ZfbX3OXePaWxn96p36WQoeG6Lruj3vjPGga31lW', 'admin', TRUE);

INSERT INTO categorias (nombre, descripcion) VALUES
('INSUMOS PRODUCTIVOS', 'Reactivos y quimicos de lixiviacion (Cianuro, Cal, Acidos, Borax)'),
('EQUIPOS DE PROTECCION PERSONAL', 'EPP, mascarillas KN95, protectores auditivos, guantes'),
('REPUESTOS MECANICOS', 'Rodamientos, correas, bandas, niples, pernos, valvulas'),
('COMBUSTIBLES Y LUBRICANTES', 'Gasoil, aceites hidraulicos, grasas de alta temperatura'),
('HERRAMIENTAS Y FERRETERIA', 'Discos de corte, llaves, tornilleria, cadenas, electrodos'),
('MATERIALES DE OPERACION', 'Sacos mineros, bolsas de muestreo, empaques, precintos'),
('LABORATORIO Y ENSAYE', 'Reactivos de analisis, crisoles, copelas, flux');

INSERT INTO proveedores (documento_fiscal, razon_social, nombre_comercial, telefono, correo, direccion, persona_contacto) VALUES
('J-30123456-7', 'QUIMICOS INDUSTRIALES DEL SUR C.A.', 'QUIMISUR', '0414-1234567', 'ventas@quimisur.com', 'Zona Industrial El Callao', 'Ing. Roberto Salazar'),
('J-30987654-1', 'DISTRIBUIDORA DE COMBUSTIBLES Y LUBRICANTES GUAYANA', 'DISCOM GUAYANA', '0424-7654321', 'contacto@discomguayana.com', 'Av. Principal Guasipati', 'Lic. Mariana Blanco'),
('J-40112233-4', 'FERRETERIA Y SUMINISTROS MINEROS EL DORADO C.A.', 'SUMINISTROS EL DORADO', '0412-5558899', 'ventas@suministroseldorado.com', 'El Dorado, Edo. Bolivar', 'Carlos Mendez'),
('J-40556677-8', 'SEGURIDAD INDUSTRIAL Y EPP DE VENEZUELA', 'SEGINPRO', '0416-3332211', 'pedidos@seginpro.com', 'Puerto Ordaz', 'Elena Gomez');

INSERT INTO centros_costo (nombre, descripcion) VALUES
('Planta Cleibert', 'Area de procesamiento y trituracion de mineral'),
('Planta Supervisor Sosa', 'Supervision de planta y lixiviacion'),
('Serv. Generales', 'Mantenimiento, taller e infraestructura general'),
('Jumbo 325', 'Maquinaria pesada de perforacion subterranea'),
('Laboratorio', 'Laboratorio quimico y ensaye de muestras'),
('Transporte de Personal', 'Flota de autobuses y logistica'),
('Camion de Almaz', 'Camiones de volteo y acarreo de mineral'),
('Mina Subterranea', 'Frente de avance y extraccion de galerias');
