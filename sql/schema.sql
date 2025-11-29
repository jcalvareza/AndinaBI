-- =====================================================
-- MODELO ESTRELLA - DATA WAREHOUSE ANDINA
-- =====================================================
-- Solución de Business Intelligence
-- Comercializadora Andina S.A.S.
-- =====================================================

-- Eliminar tablas si existen (para recreación)
DROP TABLE IF EXISTS fact_ventas CASCADE;
DROP TABLE IF EXISTS fact_inventario CASCADE;
DROP TABLE IF EXISTS fact_cartera CASCADE;
DROP TABLE IF EXISTS fact_importaciones CASCADE;
DROP TABLE IF EXISTS dim_fecha CASCADE;
DROP TABLE IF EXISTS dim_cliente CASCADE;
DROP TABLE IF EXISTS dim_producto CASCADE;
DROP TABLE IF EXISTS dim_region CASCADE;
DROP TABLE IF EXISTS dim_ejecutivo CASCADE;
DROP TABLE IF EXISTS dim_centro_logistico CASCADE;

-- =====================================================
-- DIMENSIONES
-- =====================================================

-- Dimensión Fecha
CREATE TABLE dim_fecha (
    fecha_key INTEGER PRIMARY KEY,
    fecha DATE NOT NULL UNIQUE,
    anio INTEGER NOT NULL,
    trimestre INTEGER NOT NULL,
    mes INTEGER NOT NULL,
    mes_nombre VARCHAR(20) NOT NULL,
    dia INTEGER NOT NULL,
    dia_semana INTEGER NOT NULL,
    dia_semana_nombre VARCHAR(20) NOT NULL,
    semana_anio INTEGER NOT NULL,
    es_fin_semana BOOLEAN NOT NULL,
    es_festivo BOOLEAN DEFAULT FALSE,
    periodo_fiscal VARCHAR(10) NOT NULL
);

CREATE INDEX idx_dim_fecha_anio_mes ON dim_fecha(anio, mes);
CREATE INDEX idx_dim_fecha_trimestre ON dim_fecha(anio, trimestre);

-- Dimensión Cliente
CREATE TABLE dim_cliente (
    cliente_key SERIAL PRIMARY KEY,
    cliente_id INTEGER NOT NULL UNIQUE,
    nombre_cliente VARCHAR(200) NOT NULL,
    nit VARCHAR(50),
    segmento VARCHAR(100) NOT NULL,
    region VARCHAR(100) NOT NULL,
    ciudad VARCHAR(100) NOT NULL,
    tamano_cliente VARCHAR(50) NOT NULL,
    estado VARCHAR(50) NOT NULL,
    fecha_alta DATE,
    -- Campos calculados para análisis
    es_activo BOOLEAN DEFAULT TRUE,
    score_riesgo DECIMAL(5,2),
    categoria_rfm VARCHAR(20)
);

CREATE INDEX idx_dim_cliente_segmento ON dim_cliente(segmento);
CREATE INDEX idx_dim_cliente_region ON dim_cliente(region);
CREATE INDEX idx_dim_cliente_estado ON dim_cliente(estado);

-- Dimensión Producto
CREATE TABLE dim_producto (
    producto_key SERIAL PRIMARY KEY,
    producto_id INTEGER NOT NULL UNIQUE,
    sku VARCHAR(50) NOT NULL,
    descripcion VARCHAR(200) NOT NULL,
    categoria VARCHAR(100) NOT NULL,
    subcategoria VARCHAR(100) NOT NULL,
    marca VARCHAR(100) NOT NULL,
    origen VARCHAR(50) NOT NULL,
    unidad_medida VARCHAR(20),
    costo_usd_base DECIMAL(12,2),
    precio_lista_cop DECIMAL(15,2),
    -- Campos calculados
    margen_teorico_pct DECIMAL(5,2),
    categoria_abc VARCHAR(1),
    es_activo BOOLEAN DEFAULT TRUE
);

CREATE INDEX idx_dim_producto_categoria ON dim_producto(categoria, subcategoria);
CREATE INDEX idx_dim_producto_marca ON dim_producto(marca);
CREATE INDEX idx_dim_producto_origen ON dim_producto(origen);

-- Dimensión Región
CREATE TABLE dim_region (
    region_key SERIAL PRIMARY KEY,
    region VARCHAR(100) NOT NULL,
    ciudad VARCHAR(100) NOT NULL,
    zona_geografica VARCHAR(50),
    UNIQUE(region, ciudad)
);

CREATE INDEX idx_dim_region_region ON dim_region(region);

-- Dimensión Ejecutivo
CREATE TABLE dim_ejecutivo (
    ejecutivo_key SERIAL PRIMARY KEY,
    ejecutivo VARCHAR(100) NOT NULL UNIQUE,
    codigo_ejecutivo VARCHAR(20),
    -- Campos adicionales
    region_asignada VARCHAR(100),
    fecha_ingreso DATE,
    es_activo BOOLEAN DEFAULT TRUE
);

-- Dimensión Centro Logístico
CREATE TABLE dim_centro_logistico (
    centro_key SERIAL PRIMARY KEY,
    centro_logistico VARCHAR(100) NOT NULL UNIQUE,
    ciudad VARCHAR(100),
    capacidad_m3 DECIMAL(12,2),
    es_activo BOOLEAN DEFAULT TRUE
);

-- =====================================================
-- TABLAS DE HECHOS
-- =====================================================

-- Fact Table: Ventas
CREATE TABLE fact_ventas (
    venta_key SERIAL PRIMARY KEY,
    venta_id INTEGER NOT NULL UNIQUE,
    
    -- Claves foráneas a dimensiones
    fecha_key INTEGER NOT NULL REFERENCES dim_fecha(fecha_key),
    cliente_key INTEGER NOT NULL REFERENCES dim_cliente(cliente_key),
    producto_key INTEGER NOT NULL REFERENCES dim_producto(producto_key),
    region_key INTEGER NOT NULL REFERENCES dim_region(region_key),
    ejecutivo_key INTEGER NOT NULL REFERENCES dim_ejecutivo(ejecutivo_key),
    
    -- Métricas aditivas
    cantidad INTEGER NOT NULL,
    precio_unitario_cop DECIMAL(15,2) NOT NULL,
    descuento_pct DECIMAL(5,2) DEFAULT 0,
    subtotal_cop DECIMAL(15,2) NOT NULL,
    costo_unitario_est_cop DECIMAL(15,2) NOT NULL,
    margen_total_cop DECIMAL(15,2) NOT NULL,
    
    -- Métricas calculadas
    costo_total_cop DECIMAL(15,2) GENERATED ALWAYS AS (cantidad * costo_unitario_est_cop) STORED,
    descuento_cop DECIMAL(15,2) GENERATED ALWAYS AS (subtotal_cop * descuento_pct / 100) STORED,
    venta_neta_cop DECIMAL(15,2) GENERATED ALWAYS AS (subtotal_cop - (subtotal_cop * descuento_pct / 100)) STORED,
    margen_pct DECIMAL(5,2) GENERATED ALWAYS AS (
        CASE WHEN subtotal_cop > 0 
        THEN (margen_total_cop / subtotal_cop * 100) 
        ELSE 0 END
    ) STORED,
    
    -- Atributos descriptivos
    tipo_venta VARCHAR(50),
    segmento VARCHAR(100),
    categoria VARCHAR(100),
    subcategoria VARCHAR(100)
);

CREATE INDEX idx_fact_ventas_fecha ON fact_ventas(fecha_key);
CREATE INDEX idx_fact_ventas_cliente ON fact_ventas(cliente_key);
CREATE INDEX idx_fact_ventas_producto ON fact_ventas(producto_key);
CREATE INDEX idx_fact_ventas_region ON fact_ventas(region_key);
CREATE INDEX idx_fact_ventas_ejecutivo ON fact_ventas(ejecutivo_key);
CREATE INDEX idx_fact_ventas_categoria ON fact_ventas(categoria, subcategoria);

-- Fact Table: Inventario
CREATE TABLE fact_inventario (
    inventario_key SERIAL PRIMARY KEY,
    
    -- Claves foráneas
    fecha_key INTEGER NOT NULL REFERENCES dim_fecha(fecha_key),
    producto_key INTEGER NOT NULL REFERENCES dim_producto(producto_key),
    centro_key INTEGER NOT NULL REFERENCES dim_centro_logistico(centro_key),
    
    -- Métricas
    stock_unidades INTEGER NOT NULL,
    valor_inventario_cop DECIMAL(15,2) NOT NULL,
    
    -- Métricas calculadas
    costo_unitario_promedio DECIMAL(12,2) GENERATED ALWAYS AS (
        CASE WHEN stock_unidades > 0 
        THEN valor_inventario_cop / stock_unidades 
        ELSE 0 END
    ) STORED,
    
    -- Atributos
    categoria VARCHAR(100),
    subcategoria VARCHAR(100),
    
    UNIQUE(fecha_key, producto_key, centro_key)
);

CREATE INDEX idx_fact_inventario_fecha ON fact_inventario(fecha_key);
CREATE INDEX idx_fact_inventario_producto ON fact_inventario(producto_key);
CREATE INDEX idx_fact_inventario_centro ON fact_inventario(centro_key);

-- Fact Table: Cartera
CREATE TABLE fact_cartera (
    cartera_key SERIAL PRIMARY KEY,
    documento_id INTEGER NOT NULL UNIQUE,
    
    -- Claves foráneas
    fecha_factura_key INTEGER NOT NULL REFERENCES dim_fecha(fecha_key),
    fecha_vencimiento_key INTEGER NOT NULL REFERENCES dim_fecha(fecha_key),
    cliente_key INTEGER NOT NULL REFERENCES dim_cliente(cliente_key),
    region_key INTEGER NOT NULL REFERENCES dim_region(region_key),
    
    -- Métricas
    monto_factura_cop DECIMAL(15,2) NOT NULL,
    saldo_cop DECIMAL(15,2) NOT NULL,
    dias_mora INTEGER DEFAULT 0,
    
    -- Métricas calculadas
    monto_pagado_cop DECIMAL(15,2) GENERATED ALWAYS AS (monto_factura_cop - saldo_cop) STORED,
    pct_pagado DECIMAL(5,2) GENERATED ALWAYS AS (
        CASE WHEN monto_factura_cop > 0 
        THEN ((monto_factura_cop - saldo_cop) / monto_factura_cop * 100) 
        ELSE 0 END
    ) STORED,
    
    -- Atributos
    estado VARCHAR(50) NOT NULL,
    categoria_mora VARCHAR(50),
    provision_requerida_cop DECIMAL(15,2)
);

CREATE INDEX idx_fact_cartera_fecha_factura ON fact_cartera(fecha_factura_key);
CREATE INDEX idx_fact_cartera_fecha_vencimiento ON fact_cartera(fecha_vencimiento_key);
CREATE INDEX idx_fact_cartera_cliente ON fact_cartera(cliente_key);
CREATE INDEX idx_fact_cartera_estado ON fact_cartera(estado);
CREATE INDEX idx_fact_cartera_mora ON fact_cartera(dias_mora);

-- Fact Table: Importaciones
CREATE TABLE fact_importaciones (
    importacion_key SERIAL PRIMARY KEY,
    importacion_id INTEGER NOT NULL UNIQUE,
    
    -- Claves foráneas
    fecha_orden_key INTEGER NOT NULL REFERENCES dim_fecha(fecha_key),
    fecha_llegada_key INTEGER NOT NULL REFERENCES dim_fecha(fecha_key),
    centro_key INTEGER NOT NULL REFERENCES dim_centro_logistico(centro_key),
    
    -- Métricas
    costo_mercancia_usd DECIMAL(15,2) NOT NULL,
    flete_usd DECIMAL(15,2) NOT NULL,
    arancel_cop DECIMAL(15,2) NOT NULL,
    otros_costos_cop DECIMAL(15,2) NOT NULL,
    trm DECIMAL(10,2) NOT NULL,
    
    -- Métricas calculadas
    costo_total_usd DECIMAL(15,2) GENERATED ALWAYS AS (costo_mercancia_usd + flete_usd) STORED,
    costo_total_cop DECIMAL(15,2) GENERATED ALWAYS AS (
        (costo_mercancia_usd + flete_usd) * trm + arancel_cop + otros_costos_cop
    ) STORED,
    dias_transito INTEGER,
    
    -- Atributos
    proveedor VARCHAR(200),
    pais_origen VARCHAR(100)
);

CREATE INDEX idx_fact_importaciones_fecha_orden ON fact_importaciones(fecha_orden_key);
CREATE INDEX idx_fact_importaciones_fecha_llegada ON fact_importaciones(fecha_llegada_key);
CREATE INDEX idx_fact_importaciones_centro ON fact_importaciones(centro_key);
CREATE INDEX idx_fact_importaciones_proveedor ON fact_importaciones(proveedor);

-- =====================================================
-- VISTAS ANALÍTICAS
-- =====================================================

-- Vista: Ventas con todas las dimensiones
CREATE OR REPLACE VIEW v_ventas_completo AS
SELECT 
    v.venta_id,
    f.fecha,
    f.anio,
    f.trimestre,
    f.mes,
    f.mes_nombre,
    c.nombre_cliente,
    c.nit,
    c.segmento,
    c.tamano_cliente,
    c.estado AS estado_cliente,
    p.sku,
    p.descripcion AS producto,
    p.categoria,
    p.subcategoria,
    p.marca,
    p.origen,
    r.region,
    r.ciudad,
    e.ejecutivo,
    v.cantidad,
    v.precio_unitario_cop,
    v.descuento_pct,
    v.subtotal_cop,
    v.descuento_cop,
    v.venta_neta_cop,
    v.costo_total_cop,
    v.margen_total_cop,
    v.margen_pct,
    v.tipo_venta
FROM fact_ventas v
JOIN dim_fecha f ON v.fecha_key = f.fecha_key
JOIN dim_cliente c ON v.cliente_key = c.cliente_key
JOIN dim_producto p ON v.producto_key = p.producto_key
JOIN dim_region r ON v.region_key = r.region_key
JOIN dim_ejecutivo e ON v.ejecutivo_key = e.ejecutivo_key;

-- Vista: Inventario actual
CREATE OR REPLACE VIEW v_inventario_actual AS
SELECT 
    p.sku,
    p.descripcion AS producto,
    p.categoria,
    p.subcategoria,
    p.marca,
    cl.centro_logistico,
    i.stock_unidades,
    i.valor_inventario_cop,
    i.costo_unitario_promedio,
    f.fecha AS fecha_corte
FROM fact_inventario i
JOIN dim_producto p ON i.producto_key = p.producto_key
JOIN dim_centro_logistico cl ON i.centro_key = cl.centro_key
JOIN dim_fecha f ON i.fecha_key = f.fecha_key
WHERE f.fecha = (SELECT MAX(fecha) FROM dim_fecha WHERE fecha_key IN (SELECT fecha_key FROM fact_inventario));

-- Vista: Cartera por cobrar
CREATE OR REPLACE VIEW v_cartera_cobrar AS
SELECT 
    car.documento_id,
    ff.fecha AS fecha_factura,
    fv.fecha AS fecha_vencimiento,
    c.nombre_cliente,
    c.nit,
    c.segmento,
    r.region,
    r.ciudad,
    car.monto_factura_cop,
    car.saldo_cop,
    car.monto_pagado_cop,
    car.pct_pagado,
    car.dias_mora,
    car.estado,
    car.categoria_mora
FROM fact_cartera car
JOIN dim_fecha ff ON car.fecha_factura_key = ff.fecha_key
JOIN dim_fecha fv ON car.fecha_vencimiento_key = fv.fecha_key
JOIN dim_cliente c ON car.cliente_key = c.cliente_key
JOIN dim_region r ON car.region_key = r.region_key;

-- =====================================================
-- COMENTARIOS Y DOCUMENTACIÓN
-- =====================================================

COMMENT ON TABLE fact_ventas IS 'Tabla de hechos con todas las transacciones de venta. Granularidad: una fila por venta.';
COMMENT ON TABLE fact_inventario IS 'Tabla de hechos con snapshots de inventario. Granularidad: producto-centro-fecha.';
COMMENT ON TABLE fact_cartera IS 'Tabla de hechos con documentos de cartera. Granularidad: un documento por fila.';
COMMENT ON TABLE fact_importaciones IS 'Tabla de hechos con importaciones. Granularidad: una importación por fila.';

COMMENT ON TABLE dim_fecha IS 'Dimensión de tiempo con jerarquía completa año-trimestre-mes-día.';
COMMENT ON TABLE dim_cliente IS 'Dimensión de clientes con segmentación y clasificación.';
COMMENT ON TABLE dim_producto IS 'Dimensión de productos con categorización y costos.';
COMMENT ON TABLE dim_region IS 'Dimensión geográfica con región y ciudad.';
COMMENT ON TABLE dim_ejecutivo IS 'Dimensión de ejecutivos de venta.';
COMMENT ON TABLE dim_centro_logistico IS 'Dimensión de centros de distribución.';

-- =====================================================
-- FIN DEL SCRIPT
-- =====================================================
