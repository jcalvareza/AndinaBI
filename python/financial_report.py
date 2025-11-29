"""
=====================================================
REPORTE FINANCIERO - ANDINA BUSINESS INTELLIGENCE
=====================================================
Generación de informes financieros automatizados
=====================================================
"""

import pandas as pd
import numpy as np
from pathlib import Path
from datetime import datetime

class FinancialReportGenerator:
    """Generador de reportes financieros para Andina"""
    
    def __init__(self, data_dir: str = 'output'):
        self.data_dir = Path(data_dir)
        self.load_data()
        
    def load_data(self):
        self.fact_ventas = pd.read_csv(self.data_dir / 'fact_ventas.csv')
        self.fact_importaciones = pd.read_csv(self.data_dir / 'fact_importaciones.csv')
        
    def generate_pnl(self) -> pd.DataFrame:
        """Genera un Estado de Resultados (P&L) simplificado"""
        
        # Ingresos
        ventas_brutas = self.fact_ventas['subtotal_cop'].sum()
        descuentos = self.fact_ventas['descuento_cop'].sum() if 'descuento_cop' in self.fact_ventas.columns else 0
        ventas_netas = ventas_brutas - descuentos
        
        # Costos
        costo_ventas = self.fact_ventas['costo_total_cop'].sum()
        
        # Margen
        margen_bruto = ventas_netas - costo_ventas
        
        # Gastos Operativos (Estimados/Simulados para el ejemplo)
        gastos_logistica = self.fact_importaciones['flete_usd'].sum() * 4000 # TRM aprox
        gastos_admin = ventas_netas * 0.05 # 5% de ventas
        
        ebitda = margen_bruto - gastos_logistica - gastos_admin
        
        pnl_data = {
            'Concepto': [
                'Ventas Brutas',
                '(-) Descuentos',
                '(=) Ventas Netas',
                '(-) Costo de Ventas',
                '(=) Margen Bruto',
                '(-) Gastos Logísticos',
                '(-) Gastos Administrativos',
                '(=) EBITDA'
            ],
            'Valor COP': [
                ventas_brutas,
                descuentos,
                ventas_netas,
                costo_ventas,
                margen_bruto,
                gastos_logistica,
                gastos_admin,
                ebitda
            ]
        }
        
        df_pnl = pd.DataFrame(pnl_data)
        df_pnl['% Ventas'] = (df_pnl['Valor COP'] / ventas_netas * 100).round(2)
        
        return df_pnl
        
    def generate_html_report(self, output_file: str = 'output/financial_report.html'):
        """Genera el reporte en HTML con estilos modernos y gráficos interactivos"""
        pnl = self.generate_pnl()
        
        # Preparar datos para el gráfico (Waterfall simplificado)
        chart_labels = ['Ventas Brutas', 'Descuentos', 'Costo Ventas', 'Gastos Log.', 'Gastos Admin.', 'EBITDA']
        # Valores positivos para sumas, negativos para restas en el waterfall
        # Nota: Para un waterfall chart real en Chart.js se requiere un plugin o lógica custom.
        # Aquí usaremos un Bar Chart simple para comparar magnitudes por ahora.
        
        ventas = pnl.loc[pnl['Concepto'] == 'Ventas Brutas', 'Valor COP'].values[0]
        ebitda = pnl.loc[pnl['Concepto'] == '(=) EBITDA', 'Valor COP'].values[0]
        margen = pnl.loc[pnl['Concepto'] == '(=) Margen Bruto', 'Valor COP'].values[0]
        
        html = f"""
        <!DOCTYPE html>
        <html lang="es">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>Reporte Financiero | Andina BI</title>
            <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;800&display=swap" rel="stylesheet">
            <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
            <style>
                :root {{ --primary: #2563eb; --dark: #0f172a; --light: #f8fafc; --success: #10b981; --danger: #ef4444; }}
                body {{ font-family: 'Inter', sans-serif; background: var(--light); color: var(--dark); margin: 0; padding: 40px; }}
                .container {{ max-width: 1000px; margin: 0 auto; background: white; padding: 40px; border-radius: 16px; box-shadow: 0 4px 6px -1px rgba(0,0,0,0.1); }}
                
                header {{ display: flex; justify-content: space-between; align-items: center; margin-bottom: 40px; border-bottom: 2px solid #e2e8f0; padding-bottom: 20px; }}
                h1 {{ margin: 0; font-size: 1.8rem; color: var(--primary); }}
                .meta {{ color: #64748b; font-size: 0.9rem; }}
                
                .btn-print {{ background: var(--dark); color: white; border: none; padding: 10px 20px; border-radius: 6px; cursor: pointer; font-weight: 600; display: flex; align-items: center; gap: 8px; transition: opacity 0.2s; }}
                .btn-print:hover {{ opacity: 0.9; }}
                
                .dashboard-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 30px; margin-bottom: 40px; }}
                .kpi-box {{ background: #f1f5f9; padding: 20px; border-radius: 12px; text-align: center; }}
                .kpi-value {{ font-size: 2rem; font-weight: 800; color: var(--dark); margin: 10px 0; }}
                .kpi-label {{ color: #64748b; font-size: 0.9rem; text-transform: uppercase; letter-spacing: 1px; }}
                
                table {{ width: 100%; border-collapse: collapse; margin-top: 20px; }}
                th {{ text-align: left; padding: 15px; background: #f8fafc; color: #64748b; font-weight: 600; border-bottom: 2px solid #e2e8f0; }}
                td {{ padding: 15px; border-bottom: 1px solid #e2e8f0; }}
                tr:hover {{ background-color: #f8fafc; }}
                
                .amount {{ font-family: 'Monaco', monospace; text-align: right; font-weight: 600; }}
                .total-row {{ background-color: #eff6ff; font-weight: 800; }}
                .total-row td {{ color: var(--primary); }}
                
                .chart-container {{ height: 300px; margin-top: 40px; padding: 20px; border: 1px solid #e2e8f0; border-radius: 12px; }}
                
                @media print {{
                    body {{ background: white; padding: 0; }}
                    .container {{ box-shadow: none; padding: 0; }}
                    .btn-print {{ display: none; }}
                }}
            </style>
        </head>
        <body>
            <div class="container">
                <header>
                    <div>
                        <h1>Reporte Financiero Ejecutivo</h1>
                        <div class="meta">Andina S.A.S. | Generado: {datetime.now().strftime('%d/%m/%Y %H:%M')}</div>
                    </div>
                    <button class="btn-print" onclick="window.print()">🖨️ Imprimir / PDF</button>
                </header>

                <div class="dashboard-grid">
                    <div class="kpi-box">
                        <div class="kpi-label">Ventas Netas</div>
                        <div class="kpi-value">${ventas:,.0f}</div>
                    </div>
                    <div class="kpi-box">
                        <div class="kpi-label">EBITDA Generado</div>
                        <div class="kpi-value" style="color: var(--success)">${ebitda:,.0f}</div>
                    </div>
                </div>

                <h2>Estado de Resultados (P&L)</h2>
                <table>
                    <thead>
                        <tr>
                            <th>Concepto</th>
                            <th style="text-align: right">Valor (COP)</th>
                            <th style="text-align: right">% Ventas</th>
                        </tr>
                    </thead>
                    <tbody>
                        {self._generate_table_rows(pnl)}
                    </tbody>
                </table>

                <div class="chart-container">
                    <canvas id="pnlChart"></canvas>
                </div>
            </div>

            <script>
                const ctx = document.getElementById('pnlChart').getContext('2d');
                new Chart(ctx, {{
                    type: 'bar',
                    data: {{
                        labels: ['Ventas Brutas', 'Ventas Netas', 'Margen Bruto', 'EBITDA'],
                        datasets: [{{
                            label: 'Flujo Financiero (COP)',
                            data: [{ventas}, {pnl.loc[pnl['Concepto'] == '(=) Ventas Netas', 'Valor COP'].values[0]}, {margen}, {ebitda}],
                            backgroundColor: [
                                '#94a3b8', 
                                '#2563eb', 
                                '#3b82f6', 
                                '#10b981'
                            ],
                            borderRadius: 6
                        }}]
                    }},
                    options: {{
                        responsive: true,
                        maintainAspectRatio: false,
                        plugins: {{
                            legend: {{ display: false }},
                            title: {{ display: true, text: 'Análisis de Rentabilidad' }}
                        }},
                        scales: {{
                            y: {{ beginAtZero: true }}
                        }}
                    }}
                }});
            </script>
        </body>
        </html>
        """
        
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(html)
            
        print(f"Reporte generado en {output_file}")

    def _generate_table_rows(self, df):
        rows = ""
        for _, row in df.iterrows():
            concept = row['Concepto']
            is_total = '(=)' in concept
            row_class = 'class="total-row"' if is_total else ''
            
            val_cop = f"${row['Valor COP']:,.0f}"
            pct = f"{row['% Ventas']}%"
            
            rows += f"""
            <tr {row_class}>
                <td>{concept}</td>
                <td class="amount">{val_cop}</td>
                <td class="amount">{pct}</td>
            </tr>
            """
        return rows

if __name__ == "__main__":
    report = FinancialReportGenerator()
    report.generate_html_report()
