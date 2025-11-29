# Diccionario de Datos - Data Warehouse Andina

## Tablas de Hechos

### FactVentas
Registro detallado de cada transacción de venta.
*   `venta_key`: Llave subrogada única.
*   `fecha_key`: FK a DimFecha.
*   `cliente_key`: FK a DimCliente.
*   `producto_key`: FK a DimProducto.
*   `venta_neta_cop`: Valor de la venta después de descuentos.
*   `margen_total_cop`: Utilidad bruta en pesos.
*   `margen_pct`: Margen porcentual calculado.

### FactInventario
Snapshot mensual del estado del inventario.
*   `fecha_key`: FK a DimFecha (fecha de corte).
*   `producto_key`: FK a DimProducto.
*   `centro_key`: FK a DimCentroLogistico.
*   `stock_unidades`: Cantidad física disponible.
*   `valor_inventario_cop`: Valoración monetaria del stock.

### FactCartera
Estado de cuentas por cobrar.
*   `documento_id`: Identificador de la factura.
*   `dias_mora`: Días transcurridos desde vencimiento.
*   `saldo_cop`: Valor pendiente de pago.
*   `estado`: Situación actual (Al día, En mora, Pagado).

## Dimensiones

### DimCliente
Información maestra de clientes.
*   `segmento`: Clasificación comercial (Corporativo, PYME, etc.).
*   `score_riesgo`: Calificación de riesgo crediticio (1-5).
*   `region`: Ubicación geográfica principal.

### DimProducto
Catálogo de productos.
*   `sku`: Código único de producto.
*   `categoria`: Categoría principal de negocio.
*   `margen_teorico_pct`: Margen esperado según lista de precios.

### DimFecha
Calendario maestro para análisis temporal.
*   `anio`, `trimestre`, `mes`: Jerarquía estándar.
*   `es_fin_semana`: Indicador de días no hábiles.
