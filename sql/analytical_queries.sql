-- =====================================================
-- QUERIES ANALÍTICOS - ANDINA BI
-- =====================================================
-- Colección de queries SQL útiles para análisis
-- =====================================================

-- =====================================================
-- 1. ANÁLISIS DE VENTAS
-- =====================================================

-- Top 10 productos por margen total
SELECT 
    p.categoria,
    p.subcategoria,
    p.descripcion,
    SUM(v.cantidad) AS unidades_vendidas,
    SUM(v.venta_neta_cop) AS ventas_netas,
    SUM(v.margen_total_cop) AS margen_total,
    AVG(v.margen_pct) AS margen_promedio_pct
FROM fact_ventas v
JOIN dim_producto p ON v.producto_key = p.producto_key
GROUP BY p.categoria, p.subcategoria, p.descripcion
ORDER BY margen_total DESC
LIMIT 10;

-- Ventas por región y segmento
SELECT 
    r.region,
    c.segmento,
    COUNT(DISTINCT v.venta_id) AS num_transacciones,
    COUNT(DISTINCT v.cliente_key) AS num_clientes,
    SUM(v.cantidad) AS unidades,
    SUM(v.venta_neta_cop) AS ventas_netas,
    SUM(v.margen_total_cop) AS margen_total,
    AVG(v.margen_pct) AS margen_pct
FROM fact_ventas v
JOIN dim_region r ON v.region_key = r.region_key
JOIN dim_cliente c ON v.cliente_key = c.cliente_key
GROUP BY r.region, c.segmento
ORDER BY ventas_netas DESC;

-- Tendencia mensual de ventas
SELECT 
    f.anio,
    f.mes,
    f.mes_nombre,
    COUNT(DISTINCT v.venta_id) AS num_ventas,
    SUM(v.venta_neta_cop) AS ventas_netas,
    SUM(v.margen_total_cop) AS margen_total,
    AVG(v.margen_pct) AS margen_pct,
    SUM(v.cantidad) AS unidades_vendidas
FROM fact_ventas v
JOIN dim_fecha f ON v.fecha_key = f.fecha_key
GROUP BY f.anio, f.mes, f.mes_nombre
ORDER BY f.anio, f.mes;

-- Performance por ejecutivo
SELECT 
    e.ejecutivo,
    COUNT(DISTINCT v.cliente_key) AS clientes_atendidos,
    COUNT(v.venta_id) AS num_ventas,
    SUM(v.venta_neta_cop) AS ventas_totales,
    SUM(v.margen_total_cop) AS margen_total,
    AVG(v.venta_neta_cop) AS ticket_promedio,
    AVG(v.margen_pct) AS margen_promedio_pct
FROM fact_ventas v
JOIN dim_ejecutivo e ON v.ejecutivo_key = e.ejecutivo_key
GROUP BY e.ejecutivo
ORDER BY ventas_totales DESC;

-- Análisis de descuentos vs margen
SELECT 
    CASE 
        WHEN v.descuento_pct = 0 THEN 'Sin descuento'
        WHEN v.descuento_pct <= 5 THEN '1-5%'
        WHEN v.descuento_pct <= 10 THEN '6-10%'
        WHEN v.descuento_pct <= 15 THEN '11-15%'
        ELSE 'Más de 15%'
    END AS rango_descuento,
    COUNT(*) AS num_ventas,
    SUM(v.venta_neta_cop) AS ventas_netas,
    AVG(v.margen_pct) AS margen_promedio_pct,
    SUM(v.descuento_cop) AS descuento_total
FROM fact_ventas v
GROUP BY rango_descuento
ORDER BY rango_descuento;

-- =====================================================
-- 2. ANÁLISIS DE INVENTARIO
-- =====================================================

-- Inventario actual por categoría y centro
SELECT 
    p.categoria,
    p.subcategoria,
    cl.centro_logistico,
    SUM(i.stock_unidades) AS stock_total,
    SUM(i.valor_inventario_cop) AS valor_total,
    COUNT(DISTINCT i.producto_key) AS num_productos
FROM fact_inventario i
JOIN dim_producto p ON i.producto_key = p.producto_key
JOIN dim_centro_logistico cl ON i.centro_key = cl.centro_key
JOIN dim_fecha f ON i.fecha_key = f.fecha_key
WHERE f.fecha = (SELECT MAX(fecha) FROM dim_fecha WHERE fecha_key IN (SELECT fecha_key FROM fact_inventario))
GROUP BY p.categoria, p.subcategoria, cl.centro_logistico
ORDER BY valor_total DESC;

-- Productos con baja rotación (últimos 3 meses)
WITH ventas_recientes AS (
    SELECT 
        v.producto_key,
        SUM(v.cantidad) AS unidades_vendidas
    FROM fact_ventas v
    JOIN dim_fecha f ON v.fecha_key = f.fecha_key
    WHERE f.fecha >= CURRENT_DATE - INTERVAL '3 months'
    GROUP BY v.producto_key
),
inventario_actual AS (
    SELECT 
        i.producto_key,
        SUM(i.stock_unidades) AS stock_actual,
        SUM(i.valor_inventario_cop) AS valor_inventario
    FROM fact_inventario i
    JOIN dim_fecha f ON i.fecha_key = f.fecha_key
    WHERE f.fecha = (SELECT MAX(fecha) FROM dim_fecha WHERE fecha_key IN (SELECT fecha_key FROM fact_inventario))
    GROUP BY i.producto_key
)
SELECT 
    p.sku,
    p.descripcion,
    p.categoria,
    p.subcategoria,
    ia.stock_actual,
    ia.valor_inventario,
    COALESCE(vr.unidades_vendidas, 0) AS ventas_3m,
    CASE 
        WHEN COALESCE(vr.unidades_vendidas, 0) = 0 THEN 999
        ELSE ia.stock_actual::DECIMAL / (vr.unidades_vendidas / 90.0)
    END AS dias_inventario
FROM inventario_actual ia
JOIN dim_producto p ON ia.producto_key = p.producto_key
LEFT JOIN ventas_recientes vr ON ia.producto_key = vr.producto_key
WHERE ia.stock_actual > 0
ORDER BY dias_inventario DESC
LIMIT 20;

-- Análisis ABC de inventario
WITH inventario_valor AS (
    SELECT 
        i.producto_key,
        SUM(i.valor_inventario_cop) AS valor_total
    FROM fact_inventario i
    JOIN dim_fecha f ON i.fecha_key = f.fecha_key
    WHERE f.fecha = (SELECT MAX(fecha) FROM dim_fecha WHERE fecha_key IN (SELECT fecha_key FROM fact_inventario))
    GROUP BY i.producto_key
),
inventario_ranked AS (
    SELECT 
        producto_key,
        valor_total,
        SUM(valor_total) OVER () AS valor_total_inventario,
        SUM(valor_total) OVER (ORDER BY valor_total DESC) AS valor_acumulado
    FROM inventario_valor
)
SELECT 
    p.sku,
    p.descripcion,
    p.categoria,
    ir.valor_total,
    ir.valor_acumulado,
    (ir.valor_acumulado / ir.valor_total_inventario * 100) AS pct_acumulado,
    CASE 
        WHEN (ir.valor_acumulado / ir.valor_total_inventario * 100) <= 80 THEN 'A'
        WHEN (ir.valor_acumulado / ir.valor_total_inventario * 100) <= 95 THEN 'B'
        ELSE 'C'
    END AS clasificacion_abc
FROM inventario_ranked ir
JOIN dim_producto p ON ir.producto_key = p.producto_key
ORDER BY ir.valor_total DESC;

-- =====================================================
-- 3. ANÁLISIS DE CARTERA
-- =====================================================

-- Aging de cartera
SELECT 
    CASE 
        WHEN car.dias_mora = 0 THEN 'Al día'
        WHEN car.dias_mora <= 30 THEN '1-30 días'
        WHEN car.dias_mora <= 60 THEN '31-60 días'
        WHEN car.dias_mora <= 90 THEN '61-90 días'
        WHEN car.dias_mora <= 180 THEN '91-180 días'
        ELSE 'Más de 180 días'
    END AS rango_mora,
    COUNT(*) AS num_documentos,
    SUM(car.monto_factura_cop) AS monto_total,
    SUM(car.saldo_cop) AS saldo_pendiente,
    AVG(car.dias_mora) AS dias_mora_promedio
FROM fact_cartera car
WHERE car.estado != 'Pagado'
GROUP BY rango_mora
ORDER BY 
    CASE 
        WHEN rango_mora = 'Al día' THEN 1
        WHEN rango_mora = '1-30 días' THEN 2
        WHEN rango_mora = '31-60 días' THEN 3
        WHEN rango_mora = '61-90 días' THEN 4
        WHEN rango_mora = '91-180 días' THEN 5
        ELSE 6
    END;

-- Top clientes morosos
SELECT 
    c.nombre_cliente,
    c.nit,
    c.segmento,
    r.region,
    COUNT(car.documento_id) AS num_facturas_mora,
    SUM(car.saldo_cop) AS saldo_total_mora,
    AVG(car.dias_mora) AS dias_mora_promedio,
    MAX(car.dias_mora) AS dias_mora_maximo
FROM fact_cartera car
JOIN dim_cliente c ON car.cliente_key = c.cliente_key
JOIN dim_region r ON car.region_key = r.region_key
WHERE car.estado = 'En mora'
GROUP BY c.nombre_cliente, c.nit, c.segmento, r.region
ORDER BY saldo_total_mora DESC
LIMIT 20;

-- DSO (Days Sales Outstanding) por región
WITH ventas_ultimos_90 AS (
    SELECT 
        r.region,
        SUM(v.venta_neta_cop) AS ventas_90d
    FROM fact_ventas v
    JOIN dim_fecha f ON v.fecha_key = f.fecha_key
    JOIN dim_region r ON v.region_key = r.region_key
    WHERE f.fecha >= CURRENT_DATE - INTERVAL '90 days'
    GROUP BY r.region
),
cartera_pendiente AS (
    SELECT 
        r.region,
        SUM(car.saldo_cop) AS saldo_pendiente
    FROM fact_cartera car
    JOIN dim_region r ON car.region_key = r.region_key
    WHERE car.estado != 'Pagado'
    GROUP BY r.region
)
SELECT 
    v.region,
    v.ventas_90d,
    COALESCE(cp.saldo_pendiente, 0) AS saldo_pendiente,
    CASE 
        WHEN v.ventas_90d > 0 THEN (COALESCE(cp.saldo_pendiente, 0) / v.ventas_90d * 90)
        ELSE 0
    END AS dso_dias
FROM ventas_ultimos_90 v
LEFT JOIN cartera_pendiente cp ON v.region = cp.region
ORDER BY dso_dias DESC;

-- =====================================================
-- 4. ANÁLISIS DE IMPORTACIONES
-- =====================================================

-- Costo de importación por país de origen
SELECT 
    imp.pais_origen,
    COUNT(*) AS num_importaciones,
    SUM(imp.costo_mercancia_usd) AS costo_mercancia_total_usd,
    SUM(imp.flete_usd) AS flete_total_usd,
    SUM(imp.arancel_cop) AS arancel_total_cop,
    SUM(imp.costo_total_cop) AS costo_total_cop,
    AVG(imp.trm) AS trm_promedio,
    AVG(imp.dias_transito) AS dias_transito_promedio
FROM fact_importaciones imp
GROUP BY imp.pais_origen
ORDER BY costo_total_cop DESC;

-- Análisis de proveedores
SELECT 
    imp.proveedor,
    imp.pais_origen,
    COUNT(*) AS num_importaciones,
    SUM(imp.costo_total_usd) AS costo_total_usd,
    SUM(imp.costo_total_cop) AS costo_total_cop,
    AVG(imp.dias_transito) AS dias_transito_promedio,
    MIN(fo.fecha) AS primera_importacion,
    MAX(fl.fecha) AS ultima_importacion
FROM fact_importaciones imp
JOIN dim_fecha fo ON imp.fecha_orden_key = fo.fecha_key
JOIN dim_fecha fl ON imp.fecha_llegada_key = fl.fecha_key
GROUP BY imp.proveedor, imp.pais_origen
ORDER BY costo_total_cop DESC;

-- =====================================================
-- 5. ANÁLISIS COMBINADO
-- =====================================================

-- Rentabilidad por categoría (ventas vs costos de importación)
WITH ventas_categoria AS (
    SELECT 
        v.categoria,
        SUM(v.venta_neta_cop) AS ventas_netas,
        SUM(v.margen_total_cop) AS margen_total,
        SUM(v.costo_total_cop) AS costo_ventas
    FROM fact_ventas v
    JOIN dim_fecha f ON v.fecha_key = f.fecha_key
    WHERE f.anio = EXTRACT(YEAR FROM CURRENT_DATE)
    GROUP BY v.categoria
)
SELECT 
    vc.categoria,
    vc.ventas_netas,
    vc.costo_ventas,
    vc.margen_total,
    (vc.margen_total / vc.ventas_netas * 100) AS margen_pct,
    (vc.margen_total / vc.costo_ventas * 100) AS roi_pct
FROM ventas_categoria vc
ORDER BY margen_total DESC;

-- Análisis de clientes: RFM (Recency, Frequency, Monetary)
WITH cliente_metricas AS (
    SELECT 
        v.cliente_key,
        MAX(f.fecha) AS ultima_compra,
        COUNT(DISTINCT v.venta_id) AS num_compras,
        SUM(v.venta_neta_cop) AS valor_total
    FROM fact_ventas v
    JOIN dim_fecha f ON v.fecha_key = f.fecha_key
    GROUP BY v.cliente_key
),
cliente_scores AS (
    SELECT 
        cliente_key,
        ultima_compra,
        num_compras,
        valor_total,
        CURRENT_DATE - ultima_compra AS dias_desde_ultima_compra,
        NTILE(5) OVER (ORDER BY ultima_compra DESC) AS recency_score,
        NTILE(5) OVER (ORDER BY num_compras) AS frequency_score,
        NTILE(5) OVER (ORDER BY valor_total) AS monetary_score
    FROM cliente_metricas
)
SELECT 
    c.nombre_cliente,
    c.segmento,
    cs.ultima_compra,
    cs.dias_desde_ultima_compra,
    cs.num_compras,
    cs.valor_total,
    cs.recency_score,
    cs.frequency_score,
    cs.monetary_score,
    (cs.recency_score + cs.frequency_score + cs.monetary_score) AS rfm_total,
    CASE 
        WHEN (cs.recency_score + cs.frequency_score + cs.monetary_score) >= 13 THEN 'Champions'
        WHEN (cs.recency_score + cs.frequency_score + cs.monetary_score) >= 10 THEN 'Loyal'
        WHEN (cs.recency_score + cs.frequency_score + cs.monetary_score) >= 7 THEN 'Potential'
        ELSE 'At Risk'
    END AS segmento_rfm
FROM cliente_scores cs
JOIN dim_cliente c ON cs.cliente_key = c.cliente_key
ORDER BY rfm_total DESC;

-- =====================================================
-- 6. KPIs EJECUTIVOS
-- =====================================================

-- Dashboard ejecutivo - Métricas clave
SELECT 
    'Ventas Totales' AS metrica,
    TO_CHAR(SUM(venta_neta_cop), 'FM$999,999,999,999') AS valor
FROM fact_ventas
UNION ALL
SELECT 
    'Margen Total',
    TO_CHAR(SUM(margen_total_cop), 'FM$999,999,999,999')
FROM fact_ventas
UNION ALL
SELECT 
    'Margen Promedio %',
    TO_CHAR(AVG(margen_pct), 'FM990.00') || '%'
FROM fact_ventas
UNION ALL
SELECT 
    'Clientes Activos',
    TO_CHAR(COUNT(DISTINCT cliente_key), 'FM999,999')
FROM fact_ventas
UNION ALL
SELECT 
    'Valor Inventario',
    TO_CHAR(SUM(valor_inventario_cop), 'FM$999,999,999,999')
FROM fact_inventario i
JOIN dim_fecha f ON i.fecha_key = f.fecha_key
WHERE f.fecha = (SELECT MAX(fecha) FROM dim_fecha WHERE fecha_key IN (SELECT fecha_key FROM fact_inventario))
UNION ALL
SELECT 
    'Cartera Pendiente',
    TO_CHAR(SUM(saldo_cop), 'FM$999,999,999,999')
FROM fact_cartera
WHERE estado != 'Pagado';

-- =====================================================
-- FIN DE QUERIES ANALÍTICOS
-- =====================================================
