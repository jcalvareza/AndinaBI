"""
=====================================================
PIPELINE ETL - ANDINA BUSINESS INTELLIGENCE
=====================================================
Extracción, Transformación y Carga de datos
desde CSVs al Data Warehouse
=====================================================
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from pathlib import Path
import logging
from typing import Dict, List, Tuple
import warnings

warnings.filterwarnings('ignore')

# Configuración de logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('output/etl_pipeline.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class AndinaETL:
    """Pipeline ETL para Comercializadora Andina S.A.S."""
    
    def __init__(self, data_dir: str = 'datos'):
        """
        Inicializa el pipeline ETL
        
        Args:
            data_dir: Directorio donde se encuentran los archivos CSV
        """
        self.data_dir = Path(data_dir)
        self.output_dir = Path('output')
        self.output_dir.mkdir(exist_ok=True)
        
        # DataFrames crudos
        self.df_ventas = None
        self.df_productos = None
        self.df_clientes = None
        self.df_inventario = None
        self.df_cartera = None
        self.df_importaciones = None
        
        # DataFrames transformados (dimensiones y hechos)
        self.dim_fecha = None
        self.dim_cliente = None
        self.dim_producto = None
        self.dim_region = None
        self.dim_ejecutivo = None
        self.dim_centro_logistico = None
        
        self.fact_ventas = None
        self.fact_inventario = None
        self.fact_cartera = None
        self.fact_importaciones = None
        
        logger.info("Pipeline ETL inicializado")
    
    def extract(self) -> bool:
        """
        Extrae datos de los archivos CSV
        
        Returns:
            True si la extracción fue exitosa
        """
        try:
            logger.info("=== INICIANDO EXTRACCIÓN ===")
            
            # Leer ventas
            logger.info("Leyendo ventas_andina.csv...")
            self.df_ventas = pd.read_csv(
                self.data_dir / 'ventas_andina.csv',
                parse_dates=['fecha']
            )
            logger.info(f"  ✓ {len(self.df_ventas):,} registros de ventas")
            
            # Leer productos
            logger.info("Leyendo productos_andina.csv...")
            self.df_productos = pd.read_csv(
                self.data_dir / 'productos_andina.csv'
            )
            logger.info(f"  ✓ {len(self.df_productos):,} productos")
            
            # Leer clientes
            logger.info("Leyendo clientes_andina.csv...")
            self.df_clientes = pd.read_csv(
                self.data_dir / 'clientes_andina.csv',
                parse_dates=['fecha_alta']
            )
            logger.info(f"  ✓ {len(self.df_clientes):,} clientes")
            
            # Leer inventario
            logger.info("Leyendo inventario_andina.csv...")
            self.df_inventario = pd.read_csv(
                self.data_dir / 'inventario_andina.csv',
                parse_dates=['fecha_corte']
            )
            logger.info(f"  ✓ {len(self.df_inventario):,} registros de inventario")
            
            # Leer cartera
            logger.info("Leyendo cartera_andina.csv...")
            self.df_cartera = pd.read_csv(
                self.data_dir / 'cartera_andina.csv',
                parse_dates=['fecha_factura', 'fecha_vencimiento']
            )
            logger.info(f"  ✓ {len(self.df_cartera):,} documentos de cartera")
            
            # Leer importaciones
            logger.info("Leyendo importaciones_andina.csv...")
            self.df_importaciones = pd.read_csv(
                self.data_dir / 'importaciones_andina.csv',
                parse_dates=['fecha_orden', 'fecha_llegada']
            )
            logger.info(f"  ✓ {len(self.df_importaciones):,} importaciones")
            
            logger.info("=== EXTRACCIÓN COMPLETADA ===\n")
            return True
            
        except Exception as e:
            logger.error(f"Error en extracción: {str(e)}")
            return False
    
    def transform(self) -> bool:
        """
        Transforma los datos y crea dimensiones y tablas de hechos
        
        Returns:
            True si la transformación fue exitosa
        """
        try:
            logger.info("=== INICIANDO TRANSFORMACIÓN ===")
            
            # Crear dimensiones
            self._create_dim_fecha()
            self._create_dim_cliente()
            self._create_dim_producto()
            self._create_dim_region()
            self._create_dim_ejecutivo()
            self._create_dim_centro_logistico()
            
            # Crear tablas de hechos
            self._create_fact_ventas()
            self._create_fact_inventario()
            self._create_fact_cartera()
            self._create_fact_importaciones()
            
            logger.info("=== TRANSFORMACIÓN COMPLETADA ===\n")
            return True
            
        except Exception as e:
            logger.error(f"Error en transformación: {str(e)}")
            return False
    
    def _create_dim_fecha(self):
        """Crea la dimensión de fecha"""
        logger.info("Creando dim_fecha...")
        
        # Obtener todas las fechas únicas de todas las tablas
        fechas = set()
        fechas.update(self.df_ventas['fecha'].dt.date)
        fechas.update(self.df_inventario['fecha_corte'].dt.date)
        fechas.update(self.df_cartera['fecha_factura'].dt.date)
        fechas.update(self.df_cartera['fecha_vencimiento'].dt.date)
        fechas.update(self.df_importaciones['fecha_orden'].dt.date)
        fechas.update(self.df_importaciones['fecha_llegada'].dt.date)
        
        # Crear DataFrame
        fechas_list = sorted(list(fechas))
        self.dim_fecha = pd.DataFrame({'fecha': pd.to_datetime(fechas_list)})
        
        # Agregar atributos
        self.dim_fecha['fecha_key'] = range(1, len(self.dim_fecha) + 1)
        self.dim_fecha['anio'] = self.dim_fecha['fecha'].dt.year
        self.dim_fecha['trimestre'] = self.dim_fecha['fecha'].dt.quarter
        self.dim_fecha['mes'] = self.dim_fecha['fecha'].dt.month
        self.dim_fecha['mes_nombre'] = self.dim_fecha['fecha'].dt.strftime('%B')
        self.dim_fecha['dia'] = self.dim_fecha['fecha'].dt.day
        self.dim_fecha['dia_semana'] = self.dim_fecha['fecha'].dt.dayofweek
        
        dias_semana = ['Lunes', 'Martes', 'Miércoles', 'Jueves', 'Viernes', 'Sábado', 'Domingo']
        self.dim_fecha['dia_semana_nombre'] = self.dim_fecha['dia_semana'].apply(lambda x: dias_semana[x])
        
        self.dim_fecha['semana_anio'] = self.dim_fecha['fecha'].dt.isocalendar().week
        self.dim_fecha['es_fin_semana'] = self.dim_fecha['dia_semana'].isin([5, 6])
        self.dim_fecha['periodo_fiscal'] = self.dim_fecha['anio'].astype(str) + '-Q' + self.dim_fecha['trimestre'].astype(str)
        
        logger.info(f"  ✓ {len(self.dim_fecha):,} fechas únicas")
    
    def _create_dim_cliente(self):
        """Crea la dimensión de cliente"""
        logger.info("Creando dim_cliente...")
        
        self.dim_cliente = self.df_clientes.copy()
        self.dim_cliente['cliente_key'] = range(1, len(self.dim_cliente) + 1)
        self.dim_cliente['es_activo'] = self.dim_cliente['estado'] == 'Activo'
        
        # Calcular score de riesgo basado en estado
        self.dim_cliente['score_riesgo'] = self.dim_cliente['estado'].map({
            'Activo': 1.0,
            'Inactivo': 5.0
        })
        
        logger.info(f"  ✓ {len(self.dim_cliente):,} clientes")
    
    def _create_dim_producto(self):
        """Crea la dimensión de producto"""
        logger.info("Creando dim_producto...")
        
        self.dim_producto = self.df_productos.copy()
        self.dim_producto['producto_key'] = range(1, len(self.dim_producto) + 1)
        self.dim_producto['es_activo'] = True
        
        # Calcular margen teórico
        self.dim_producto['margen_teorico_pct'] = (
            (self.dim_producto['precio_lista_cop'] - 
             self.dim_producto['costo_usd_base'] * 4000) / 
            self.dim_producto['precio_lista_cop'] * 100
        ).round(2)
        
        logger.info(f"  ✓ {len(self.dim_producto):,} productos")
    
    def _create_dim_region(self):
        """Crea la dimensión de región"""
        logger.info("Creando dim_region...")
        
        # Obtener regiones y ciudades únicas de ventas y clientes
        regiones_ventas = self.df_ventas[['region', 'ciudad']].drop_duplicates()
        regiones_clientes = self.df_clientes[['region', 'ciudad']].drop_duplicates()
        
        self.dim_region = pd.concat([regiones_ventas, regiones_clientes]).drop_duplicates()
        self.dim_region['region_key'] = range(1, len(self.dim_region) + 1)
        self.dim_region['zona_geografica'] = 'Colombia'
        
        logger.info(f"  ✓ {len(self.dim_region):,} regiones/ciudades")
    
    def _create_dim_ejecutivo(self):
        """Crea la dimensión de ejecutivo"""
        logger.info("Creando dim_ejecutivo...")
        
        ejecutivos = self.df_ventas['ejecutivo'].unique()
        self.dim_ejecutivo = pd.DataFrame({'ejecutivo': ejecutivos})
        self.dim_ejecutivo['ejecutivo_key'] = range(1, len(self.dim_ejecutivo) + 1)
        self.dim_ejecutivo['codigo_ejecutivo'] = [f'EJ{i:03d}' for i in range(1, len(self.dim_ejecutivo) + 1)]
        self.dim_ejecutivo['es_activo'] = True
        
        logger.info(f"  ✓ {len(self.dim_ejecutivo):,} ejecutivos")
    
    def _create_dim_centro_logistico(self):
        """Crea la dimensión de centro logístico"""
        logger.info("Creando dim_centro_logistico...")
        
        centros = self.df_inventario['centro_logistico'].unique()
        self.dim_centro_logistico = pd.DataFrame({'centro_logistico': centros})
        self.dim_centro_logistico['centro_key'] = range(1, len(self.dim_centro_logistico) + 1)
        self.dim_centro_logistico['ciudad'] = self.dim_centro_logistico['centro_logistico']
        self.dim_centro_logistico['es_activo'] = True
        
        logger.info(f"  ✓ {len(self.dim_centro_logistico):,} centros logísticos")
    
    def _create_fact_ventas(self):
        """Crea la tabla de hechos de ventas"""
        logger.info("Creando fact_ventas...")
        
        # Merge con dimensiones para obtener keys
        df = self.df_ventas.copy()
        
        # Fecha Key
        df['fecha_date'] = df['fecha'].dt.date
        self.dim_fecha['fecha_date'] = self.dim_fecha['fecha'].dt.date
        df = df.merge(self.dim_fecha[['fecha_date', 'fecha_key']], on='fecha_date', how='left')
        
        # Cliente Key
        df = df.merge(self.dim_cliente[['cliente_id', 'cliente_key']], on='cliente_id', how='left')
        
        # Producto Key
        df = df.merge(self.dim_producto[['producto_id', 'producto_key']], on='producto_id', how='left')
        
        # Region Key
        df = df.merge(self.dim_region[['region', 'ciudad', 'region_key']], on=['region', 'ciudad'], how='left')
        
        # Ejecutivo Key
        df = df.merge(self.dim_ejecutivo[['ejecutivo', 'ejecutivo_key']], on='ejecutivo', how='left')
        
        # Calcular métricas derivadas
        df['costo_total_cop'] = df['cantidad'] * df['costo_unitario_est_cop']
        df['descuento_cop'] = df['subtotal_cop'] * df['descuento_pct'] / 100
        df['venta_neta_cop'] = df['subtotal_cop'] - df['descuento_cop']
        df['margen_pct'] = np.where(df['subtotal_cop'] > 0, (df['margen_total_cop'] / df['subtotal_cop'] * 100), 0)
        
        # Seleccionar y renombrar columnas
        self.fact_ventas = df[[
            'venta_id', 'fecha_key', 'cliente_key', 'producto_key', 'region_key', 'ejecutivo_key',
            'cantidad', 'precio_unitario_cop', 'descuento_pct', 'subtotal_cop',
            'costo_unitario_est_cop', 'margen_total_cop', 'tipo_venta',
            'segmento', 'categoria', 'subcategoria',
            'costo_total_cop', 'descuento_cop', 'venta_neta_cop', 'margen_pct'
        ]]
        
        self.fact_ventas['venta_key'] = range(1, len(self.fact_ventas) + 1)
        
        logger.info(f"  ✓ {len(self.fact_ventas):,} registros en fact_ventas")
    
    def _create_fact_inventario(self):
        """Crea la tabla de hechos de inventario"""
        logger.info("Creando fact_inventario...")
        
        df = self.df_inventario.copy()
        
        # Fecha Key
        df['fecha_date'] = df['fecha_corte'].dt.date
        df = df.merge(self.dim_fecha[['fecha_date', 'fecha_key']], on='fecha_date', how='left')
        
        # Producto Key
        df = df.merge(self.dim_producto[['producto_id', 'producto_key']], on='producto_id', how='left')
        
        # Centro Key
        df = df.merge(self.dim_centro_logistico[['centro_logistico', 'centro_key']], on='centro_logistico', how='left')
        
        # Calcular métricas derivadas
        df['costo_unitario_promedio'] = np.where(df['stock_unidades'] > 0, df['valor_inventario_cop'] / df['stock_unidades'], 0)
        
        self.fact_inventario = df[[
            'fecha_key', 'producto_key', 'centro_key',
            'stock_unidades', 'valor_inventario_cop',
            'categoria', 'subcategoria',
            'costo_unitario_promedio'
        ]]
        
        self.fact_inventario['inventario_key'] = range(1, len(self.fact_inventario) + 1)
        
        logger.info(f"  ✓ {len(self.fact_inventario):,} registros en fact_inventario")
    
    def _create_fact_cartera(self):
        """Crea la tabla de hechos de cartera"""
        logger.info("Creando fact_cartera...")
        
        df = self.df_cartera.copy()
        
        # Fecha Factura Key
        df['fecha_factura_date'] = df['fecha_factura'].dt.date
        dim_fecha_factura = self.dim_fecha[['fecha_date', 'fecha_key']].rename(columns={'fecha_key': 'fecha_factura_key'})
        df = df.merge(dim_fecha_factura, left_on='fecha_factura_date', right_on='fecha_date', how='left')
        
        # Fecha Vencimiento Key
        df['fecha_vencimiento_date'] = df['fecha_vencimiento'].dt.date
        dim_fecha_vencimiento = self.dim_fecha[['fecha_date', 'fecha_key']].rename(columns={'fecha_key': 'fecha_vencimiento_key'})
        df = df.merge(dim_fecha_vencimiento, left_on='fecha_vencimiento_date', right_on='fecha_date', how='left')
        
        # Cliente Key
        df = df.merge(self.dim_cliente[['cliente_id', 'cliente_key']], on='cliente_id', how='left')
        
        # Region Key
        df = df.merge(self.dim_region[['region', 'ciudad', 'region_key']], on=['region', 'ciudad'], how='left')
        
        # Calcular categoría de mora
        def get_categoria_mora(dias):
            if dias <= 0: return 'Al día'
            if dias <= 30: return '1-30 días'
            if dias <= 60: return '31-60 días'
            if dias <= 90: return '61-90 días'
            return '> 90 días'
            
        df['categoria_mora'] = df['dias_mora'].apply(get_categoria_mora)
        
        # Calcular provisión requerida (regla de negocio simple)
        def get_provision(dias):
            if dias <= 0: return 0
            if dias <= 90: return 0.05
            if dias <= 180: return 0.20
            if dias <= 360: return 0.50
            return 1.0
            
        df['provision_requerida_cop'] = df['saldo_cop'] * df['dias_mora'].apply(get_provision)
        
        # Calcular métricas derivadas
        df['monto_pagado_cop'] = df['monto_factura_cop'] - df['saldo_cop']
        df['pct_pagado'] = np.where(df['monto_factura_cop'] > 0, (df['monto_pagado_cop'] / df['monto_factura_cop'] * 100), 0)
        
        self.fact_cartera = df[[
            'documento_id', 'fecha_factura_key', 'fecha_vencimiento_key', 'cliente_key', 'region_key',
            'monto_factura_cop', 'saldo_cop', 'dias_mora', 'estado',
            'categoria_mora', 'provision_requerida_cop',
            'monto_pagado_cop', 'pct_pagado'
        ]]
        
        self.fact_cartera['cartera_key'] = range(1, len(self.fact_cartera) + 1)
        
        logger.info(f"  ✓ {len(self.fact_cartera):,} registros en fact_cartera")
    
    def _create_fact_importaciones(self):
        """Crea la tabla de hechos de importaciones"""
        logger.info("Creando fact_importaciones...")
        
        df = self.df_importaciones.copy()
        
        # Fecha Orden Key
        df['fecha_orden_date'] = df['fecha_orden'].dt.date
        dim_fecha_orden = self.dim_fecha[['fecha_date', 'fecha_key']].rename(columns={'fecha_key': 'fecha_orden_key'})
        df = df.merge(dim_fecha_orden, left_on='fecha_orden_date', right_on='fecha_date', how='left')
        
        # Fecha Llegada Key
        df['fecha_llegada_date'] = df['fecha_llegada'].dt.date
        dim_fecha_llegada = self.dim_fecha[['fecha_date', 'fecha_key']].rename(columns={'fecha_key': 'fecha_llegada_key'})
        df = df.merge(dim_fecha_llegada, left_on='fecha_llegada_date', right_on='fecha_date', how='left')
        
        # Centro Key
        df = df.merge(self.dim_centro_logistico[['centro_logistico', 'centro_key']], on='centro_logistico', how='left')
        
        # Calcular días tránsito
        df['dias_transito'] = (df['fecha_llegada'] - df['fecha_orden']).dt.days
        
        # Calcular métricas derivadas
        df['costo_total_usd'] = df['costo_mercancia_usd'] + df['flete_usd']
        df['costo_total_cop'] = (df['costo_mercancia_usd'] + df['flete_usd']) * df['trm'] + df['arancel_cop'] + df['otros_costos_cop']
        
        self.fact_importaciones = df[[
            'importacion_id', 'fecha_orden_key', 'fecha_llegada_key', 'centro_key',
            'costo_mercancia_usd', 'flete_usd', 'arancel_cop', 'otros_costos_cop', 'trm',
            'dias_transito', 'proveedor', 'pais_origen',
            'costo_total_usd', 'costo_total_cop'
        ]]
        
        self.fact_importaciones['importacion_key'] = range(1, len(self.fact_importaciones) + 1)
        
        logger.info(f"  ✓ {len(self.fact_importaciones):,} registros en fact_importaciones")
    
    def load(self) -> bool:
        """
        Carga los datos transformados a archivos CSV (simulando Data Warehouse)
        
        Returns:
            True si la carga fue exitosa
        """
        try:
            logger.info("=== INICIANDO CARGA ===")
            
            # Guardar dimensiones
            self.dim_fecha.to_csv(self.output_dir / 'dim_fecha.csv', index=False)
            self.dim_cliente.to_csv(self.output_dir / 'dim_cliente.csv', index=False)
            self.dim_producto.to_csv(self.output_dir / 'dim_producto.csv', index=False)
            self.dim_region.to_csv(self.output_dir / 'dim_region.csv', index=False)
            self.dim_ejecutivo.to_csv(self.output_dir / 'dim_ejecutivo.csv', index=False)
            self.dim_centro_logistico.to_csv(self.output_dir / 'dim_centro_logistico.csv', index=False)
            
            # Guardar tablas de hechos
            self.fact_ventas.to_csv(self.output_dir / 'fact_ventas.csv', index=False)
            self.fact_inventario.to_csv(self.output_dir / 'fact_inventario.csv', index=False)
            self.fact_cartera.to_csv(self.output_dir / 'fact_cartera.csv', index=False)
            self.fact_importaciones.to_csv(self.output_dir / 'fact_importaciones.csv', index=False)
            
            logger.info("=== CARGA COMPLETADA ===\n")
            return True
            
        except Exception as e:
            logger.error(f"Error en carga: {str(e)}")
            return False
            
    def run(self):
        """Ejecuta el pipeline completo"""
        logger.info("Iniciando ejecución del pipeline ETL")
        
        if self.extract():
            if self.transform():
                if self.load():
                    logger.info("Pipeline ETL ejecutado exitosamente")
                    return True
        
        logger.error("Pipeline ETL falló")
        return False

if __name__ == "__main__":
    etl = AndinaETL()
    etl.run()
