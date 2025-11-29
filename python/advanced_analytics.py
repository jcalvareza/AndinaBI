"""
=====================================================
ANÁLISIS AVANZADO - ANDINA BUSINESS INTELLIGENCE
=====================================================
Modelos de Machine Learning para detección de anomalías,
clustering y forecasting
=====================================================
"""

import pandas as pd
import numpy as np
from sklearn.ensemble import IsolationForest
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.impute import SimpleImputer
import joblib
from pathlib import Path
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class AdvancedAnalytics:
    """Motor de análisis avanzado para Andina"""
    
    def __init__(self, data_dir: str = 'output'):
        self.data_dir = Path(data_dir)
        self.models_dir = Path('models')
        self.models_dir.mkdir(exist_ok=True)
        self.load_data()
        
    def load_data(self):
        """Carga datos necesarios"""
        self.fact_ventas = pd.read_csv(self.data_dir / 'fact_ventas.csv')
        self.dim_cliente = pd.read_csv(self.data_dir / 'dim_cliente.csv')
        
    def detect_anomalies(self) -> pd.DataFrame:
        """
        Detecta transacciones anómalas usando Isolation Forest
        """
        logger.info("Ejecutando detección de anomalías...")
        
        # Preparar datos
        features = ['cantidad', 'precio_unitario_cop', 'descuento_pct', 'margen_pct']
        X = self.fact_ventas[features].copy()
        
        # Imputar valores faltantes si los hay
        imputer = SimpleImputer(strategy='mean')
        X_imputed = imputer.fit_transform(X)
        
        # Entrenar modelo
        iso_forest = IsolationForest(contamination=0.01, random_state=42)
        anomalies = iso_forest.fit_predict(X_imputed)
        
        # Agregar resultados
        results = self.fact_ventas.copy()
        results['es_anomalia'] = anomalies == -1
        
        anomalas = results[results['es_anomalia']]
        logger.info(f"Detectadas {len(anomalas)} transacciones anómalas")
        
        return anomalas
        
    def segment_customers(self) -> pd.DataFrame:
        """
        Segmentación de clientes usando RFM + K-Means
        """
        logger.info("Ejecutando segmentación de clientes...")
        
        # Calcular RFM
        rfm = self.fact_ventas.groupby('cliente_key').agg({
            'fecha_key': 'max', # Proxy para Recency (usando key por simplicidad)
            'venta_id': 'count', # Frequency
            'venta_neta_cop': 'sum' # Monetary
        }).rename(columns={
            'fecha_key': 'recency',
            'venta_id': 'frequency',
            'venta_neta_cop': 'monetary'
        })
        
        # Escalar datos
        scaler = StandardScaler()
        rfm_scaled = scaler.fit_transform(rfm)
        
        # Clustering
        kmeans = KMeans(n_clusters=4, random_state=42)
        clusters = kmeans.fit_predict(rfm_scaled)
        
        rfm['cluster'] = clusters
        
        # Asignar nombres a segmentos
        segment_map = {
            0: 'Bronce',
            1: 'Plata',
            2: 'Oro',
            3: 'Platino'
        }
        # Nota: La asignación real dependería de los centroides, aquí se simplifica
        # En producción se debe analizar los centroides para etiquetar correctamente
        
        return rfm
        
    def forecast_sales(self) -> pd.DataFrame:
        """
        Pronóstico de ventas simple (Moving Average)
        Nota: Para producción usar Prophet o ARIMA
        """
        logger.info("Ejecutando forecast de ventas...")
        
        # Agrupar por fecha
        daily_sales = self.fact_ventas.groupby('fecha_key')['venta_neta_cop'].sum().reset_index()
        
        # Calcular media móvil 30 días
        daily_sales['forecast_30d'] = daily_sales['venta_neta_cop'].rolling(window=30).mean()
        
        return daily_sales

if __name__ == "__main__":
    analytics = AdvancedAnalytics()
    anomalies = analytics.detect_anomalies()
    segments = analytics.segment_customers()
    forecast = analytics.forecast_sales()
    
    print(f"Anomalías detectadas: {len(anomalies)}")
    print(f"Clientes segmentados: {len(segments)}")
