"""
=====================================================
ORQUESTADOR PIPELINE - ANDINA BI
=====================================================
Ejecuta todo el flujo de datos y análisis
=====================================================
"""

import logging
import sys
from etl_pipeline import AndinaETL
from kpi_calculator import KPICalculator
from advanced_analytics import AdvancedAnalytics
from financial_report import FinancialReportGenerator
from problem_detector import ProblemDetector
from solutions_roadmap import SolutionsRoadmap

# Configuración de logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

def main():
    logger.info(">>> INICIANDO PIPELINE COMPLETO ANDINA BI <<<")
    
    # 1. ETL
    logger.info("1. Ejecutando ETL...")
    etl = AndinaETL()
    if not etl.run():
        logger.error("ETL falló. Abortando.")
        return
        
    # 2. KPIs
    logger.info("2. Calculando KPIs...")
    kpi = KPICalculator()
    sales_kpis = kpi.get_sales_kpis()
    logger.info(f"   Ventas Totales: ${sales_kpis['total_ventas']:,.0f}")
    
    # 3. Análisis Avanzado
    logger.info("3. Ejecutando Modelos ML...")
    analytics = AdvancedAnalytics()
    anomalies = analytics.detect_anomalies()
    logger.info(f"   Anomalías detectadas: {len(anomalies)}")
    
    # 4. Reporte Financiero
    logger.info("4. Generando Reporte Financiero...")
    fin_report = FinancialReportGenerator()
    fin_report.generate_html_report()
    
    # 5. Detección de Problemas
    logger.info("5. Analizando Problemas de Negocio...")
    detector = ProblemDetector()
    problems = detector.detect_problems()
    logger.info(f"   Problemas detectados: {len(problems)}")
    
    # 6. Roadmap
    logger.info("6. Generando Roadmap de Soluciones...")
    roadmap_gen = SolutionsRoadmap()
    roadmap = roadmap_gen.generate_roadmap(problems)
    
    logger.info(">>> PIPELINE COMPLETADO EXITOSAMENTE <<<")

if __name__ == "__main__":
    main()
