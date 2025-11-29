"""
=====================================================
CALCULADORA DE KPIs - ANDINA BUSINESS INTELLIGENCE
=====================================================
Cálculo de métricas clave de negocio
=====================================================
"""

import pandas as pd
import numpy as np
from pathlib import Path
from typing import Dict, Any

class KPICalculator:
    """Calculadora de KPIs para Comercializadora Andina S.A.S."""
    
    def __init__(self, data_dir: str = 'output'):
        self.data_dir = Path(data_dir)
        self.load_data()
        
    def load_data(self):
        """Carga los datos procesados del Data Warehouse"""
        self.fact_ventas = pd.read_csv(self.data_dir / 'fact_ventas.csv')
        self.fact_inventario = pd.read_csv(self.data_dir / 'fact_inventario.csv')
        self.fact_cartera = pd.read_csv(self.data_dir / 'fact_cartera.csv')
        self.dim_fecha = pd.read_csv(self.data_dir / 'dim_fecha.csv')
        
    def get_sales_kpis(self) -> Dict[str, Any]:
        """Calcula KPIs de Ventas"""
        total_ventas = self.fact_ventas['venta_neta_cop'].sum()
        total_margen = self.fact_ventas['margen_total_cop'].sum()
        margen_pct = (total_margen / total_ventas * 100) if total_ventas > 0 else 0
        ticket_promedio = self.fact_ventas['venta_neta_cop'].mean()
        
        return {
            'total_ventas': total_ventas,
            'total_margen': total_margen,
            'margen_pct': margen_pct,
            'ticket_promedio': ticket_promedio,
            'num_transacciones': len(self.fact_ventas)
        }
        
    def get_inventory_kpis(self) -> Dict[str, Any]:
        """Calcula KPIs de Inventario"""
        # Usar el último snapshot de inventario
        ultima_fecha_key = self.fact_inventario['fecha_key'].max()
        inventario_actual = self.fact_inventario[self.fact_inventario['fecha_key'] == ultima_fecha_key]
        
        valor_inventario = inventario_actual['valor_inventario_cop'].sum()
        unidades_stock = inventario_actual['stock_unidades'].sum()
        
        return {
            'valor_inventario': valor_inventario,
            'unidades_stock': unidades_stock,
            'num_referencias': len(inventario_actual)
        }
        
    def get_portfolio_kpis(self) -> Dict[str, Any]:
        """Calcula KPIs de Cartera"""
        cartera_pendiente = self.fact_cartera[self.fact_cartera['estado'] != 'Pagado']
        
        total_cartera = cartera_pendiente['saldo_cop'].sum()
        cartera_vencida = cartera_pendiente[cartera_pendiente['dias_mora'] > 0]['saldo_cop'].sum()
        indice_mora = (cartera_vencida / total_cartera * 100) if total_cartera > 0 else 0
        dso = self.fact_cartera['dias_mora'].mean() # Simplificado
        
        return {
            'total_cartera': total_cartera,
            'cartera_vencida': cartera_vencida,
            'indice_mora': indice_mora,
            'dso_promedio': dso
        }

if __name__ == "__main__":
    kpi = KPICalculator()
    print("Ventas:", kpi.get_sales_kpis())
    print("Inventario:", kpi.get_inventory_kpis())
    print("Cartera:", kpi.get_portfolio_kpis())
