-- ==========================================================
-- SISTEMA DE GESTIÓN DE INVENTARIO - MINERA LOS CABALLOS
-- Script DDL para PostgreSQL / pgAdmin 4
-- Elaborado por: Ing. Carlos Zorrilla
-- ==========================================================

-- 1. Tabla de Usuarios
CREATE TABLE IF NOT EXISTS usuarios (
    id SERIAL PRIMARY KEY,
    nombre_usuario VARCHAR(50) UNIQUE NOT NULL,
    nombre_completo VARCHAR(100) NOT NULL,
    correo VARCHAR(100) UNIQUE,
    contrasena_hash VARCHAR(255) NOT NULL,
    rol VARCHAR(20) DEFAULT 'almacenero',
    activo BOOLEAN DEFAULT TRUE,
    fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 2. Tabla de Categorías de Productos
CREATE TABLE IF NOT EXISTS categorias (
    id SERIAL PRIMARY KEY,
    nombre VARCHAR(100) UNIQUE NOT NULL,
    descripcion VARCHAR(255),
    activo BOOLEAN DEFAULT TRUE,
    fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 3. Tabla de Proveedores
CREATE TABLE IF NOT EXISTS proveedores (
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

-- 4. Tabla de Centros de Costo / Áreas Operativas
CREATE TABLE IF NOT EXISTS centros_costo (
    id SERIAL PRIMARY KEY,
    nombre VARCHAR(100) UNIQUE NOT NULL,
    descripcion VARCHAR(255),
    activo BOOLEAN DEFAULT TRUE
);

-- 5. Tabla de Productos (Catálogo Maestro y Stock PMP)
CREATE TABLE IF NOT EXISTS productos (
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

-- 6. Tabla de Movimientos (Cabecera de Notas de Entrega, Facturas y Vales)
CREATE TABLE IF NOT EXISTS movimientos (
    id SERIAL PRIMARY KEY,
    numero_movimiento INT,
    tipo_movimiento VARCHAR(20) NOT NULL, -- 'entrada', 'salida', 'carga_inicial'
    tipo_documento VARCHAR(50) DEFAULT 'nota_entrega', -- 'nota_entrega', 'factura', 'vale_interno', 'guia_despacho'
    numero_documento VARCHAR(100), -- N° de Nota de Entrega o Factura
    archivo_anexo VARCHAR(255), -- Enlace o foto de la nota física
    id_proveedor INT REFERENCES proveedores(id) ON DELETE SET NULL,
    centro_costo VARCHAR(100),
    receptor_solicitante VARCHAR(100),
    registrado_por VARCHAR(100),
    estado VARCHAR(20) DEFAULT 'activo', -- 'activo', 'anulado'
    motivo_anulacion TEXT,
    notas TEXT,
    fecha_registro TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 7. Tabla de Detalle de Movimientos (Líneas de Producto por Vale)
CREATE TABLE IF NOT EXISTS detalle_movimientos (
    id SERIAL PRIMARY KEY,
    id_movimiento INT NOT NULL REFERENCES movimientos(id) ON DELETE CASCADE,
    id_producto INT NOT NULL REFERENCES productos(id) ON DELETE RESTRICT,
    cantidad NUMERIC(12, 2) NOT NULL,
    costo_unitario NUMERIC(12, 4) NOT NULL,
    costo_total NUMERIC(14, 2) NOT NULL,
    notas VARCHAR(255)
);

-- ==========================================================
-- DATOS SEMILLA INICIALES
-- ==========================================================

-- Sembrar Usuario Administrador (Clave: admin123)
INSERT INTO usuarios (nombre_usuario, nombre_completo, correo, contrasena_hash, rol, activo)
VALUES ('admin', 'Ing. Carlos Zorrilla', 'carlos.zorrilla@mineraloscaballos.com', '$2b$12$EixZaYVK1fsbw1ZfbX3OXePaWxn96p36WQoeG6Lruj3vjPGga31lW', 'admin', TRUE)
ON CONFLICT (nombre_usuario) DO NOTHING;

-- Sembrar Categorías
INSERT INTO categorias (nombre, descripcion) VALUES
('INSUMOS PRODUCTIVOS', 'Reactivos y químicos de lixiviación (Cianuro, Cal, Ácidos, Bórax)'),
('EQUIPOS DE PROTECCION PERSONAL', 'EPP, mascarillas KN95, protectores auditivos, guantes'),
('REPUESTOS MECANICOS', 'Rodamientos, correas, bandas, niples, pernos, válvulas'),
('COMBUSTIBLES Y LUBRICANTES', 'Gasoil, aceites hidráulicos, grasas de alta temperatura'),
('HERRAMIENTAS Y FERRETERIA', 'Discos de corte, llaves, tornillería, cadenas, electrodos'),
('MATERIALES DE OPERACION', 'Sacos mineros, bolsas de muestreo, empaques, precintos'),
('LABORATORIO Y ENSAYE', 'Reactivos de análisis, crisoles, copelas, flux')
ON CONFLICT (nombre) DO NOTHING;

-- Sembrar Proveedores
INSERT INTO proveedores (documento_fiscal, razon_social, nombre_comercial, telefono, correo, direccion, persona_contacto) VALUES
('J-30123456-7', 'QUIMICOS INDUSTRIALES DEL SUR C.A.', 'QUIMISUR', '0414-1234567', 'ventas@quimisur.com', 'Zona Industrial El Callao', 'Ing. Roberto Salazar'),
('J-30987654-1', 'DISTRIBUIDORA DE COMBUSTIBLES Y LUBRICANTES GUAYANA', 'DISCOM GUAYANA', '0424-7654321', 'contacto@discomguayana.com', 'Av. Principal Guasipati', 'Lic. Mariana Blanco'),
('J-40112233-4', 'FERRETERIA Y SUMINISTROS MINEROS EL DORADO C.A.', 'SUMINISTROS EL DORADO', '0412-5558899', 'ventas@suministroseldorado.com', 'El Dorado, Edo. Bolívar', 'Carlos Méndez'),
('J-40556677-8', 'SEGURIDAD INDUSTRIAL Y EPP DE VENEZUELA', 'SEGINPRO', '0416-3332211', 'pedidos@seginpro.com', 'Puerto Ordaz', 'Elena Gómez')
ON CONFLICT (documento_fiscal) DO NOTHING;

-- Sembrar Centros de Costo
INSERT INTO centros_costo (nombre, descripcion) VALUES
('Planta Cleibert', 'Área de procesamiento y trituración de mineral'),
('Planta Supervisor Sosa', 'Supervisión de planta y lixiviación'),
('Serv. Generales', 'Mantenimiento, taller e infraestructura general'),
('Jumbo 325', 'Maquinaria pesada de perforación subterránea'),
('Laboratorio', 'Laboratorio químico y ensaye de muestras'),
('Transporte de Personal', 'Flota de autobuses y logística'),
('Camión de Almaz', 'Camiones de volteo y acarreo de mineral'),
('Mina Subterránea', 'Frente de avance y extracción de galerías')
ON CONFLICT (nombre) DO NOTHING;
