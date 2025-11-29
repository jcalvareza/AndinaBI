# Solución de Business Intelligence - Comercializadora Andina S.A.S.

Esta solución proporciona una plataforma integral de análisis de datos para Comercializadora Andina, transformando datos operativos en insights estratégicos.

## Arquitectura

La solución sigue una arquitectura moderna de BI:

1.  **Fuentes de Datos**: Archivos CSV (Ventas, Inventario, Cartera, etc.)
2.  **ETL Pipeline**: Python (Pandas) para extracción, limpieza y transformación.
3.  **Data Warehouse**: Modelo Estrella (Star Schema) almacenado en CSVs procesados (simulando DB).
4.  **Analytics Engine**: Python (Scikit-learn) para ML y detección de anomalías.
5.  **Visualización**: Dashboard Web interactivo (HTML/JS/Chart.js) y Reportes HTML estáticos.

## Estructura del Proyecto

```
nuevo andina/
├── datos/                  # Datos fuente (CSV originales)
├── sql/                    # Scripts SQL (Schema y Queries)
├── python/                 # Código fuente Python
│   ├── etl_pipeline.py     # Proceso ETL
│   ├── kpi_calculator.py   # Cálculo de métricas
│   ├── advanced_analytics.py # Modelos ML
│   ├── financial_report.py # Generador de reportes
│   ├── problem_detector.py # Motor de reglas de negocio
│   ├── solutions_roadmap.py # Generador de estrategias
│   └── run_full_pipeline.py # Orquestador principal
├── dashboard/              # Aplicación Web
│   ├── index.html
│   ├── dashboard.css
│   └── dashboard.js
├── output/                 # Resultados generados (DW y Reportes)
└── docs/                   # Documentación
```

## Instalación y Ejecución

1.  **Requisitos**: Python 3.8+, Pandas, Numpy, Scikit-learn, Jinja2.
    ```bash
    pip install pandas numpy scikit-learn jinja2
    ```

2.  **Ejecutar Pipeline Completo**:
    ```bash
    python python/run_full_pipeline.py
    ```
    Esto ejecutará el ETL, calculará KPIs, correrá modelos de ML y generará los reportes en la carpeta `output/`.

3.  **Ver Dashboard**:
    Abrir `dashboard/index.html` en cualquier navegador web moderno.

## Componentes Clave

*   **Modelo Estrella**: Tablas de hechos (Ventas, Inventario, Cartera) y Dimensiones (Cliente, Producto, Tiempo).
*   **Detección de Anomalías**: Algoritmo Isolation Forest para identificar transacciones inusuales.
*   **Segmentación**: Clustering K-Means para agrupar clientes por comportamiento (RFM).
*   **Roadmap Estratégico**: Generación automática de planes de acción basados en problemas detectados.

## Contacto

Desarrollado por el equipo de Data & Analytics.
