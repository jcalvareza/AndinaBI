"""
=====================================================
DETECTOR DE PROBLEMAS - ANDINA BUSINESS INTELLIGENCE
=====================================================
Identificación automática de problemas de negocio
y generación de recomendaciones
=====================================================
"""

import pandas as pd
from pathlib import Path
from typing import List, Dict

class ProblemDetector:
    """Detector de problemas de negocio para Andina"""
    
    def __init__(self, data_dir: str = 'output'):
        self.data_dir = Path(data_dir)
        self.load_data()
        
    def load_data(self):
        self.fact_ventas = pd.read_csv(self.data_dir / 'fact_ventas.csv')
        self.fact_inventario = pd.read_csv(self.data_dir / 'fact_inventario.csv')
        self.fact_cartera = pd.read_csv(self.data_dir / 'fact_cartera.csv')
        
    def detect_problems(self) -> List[Dict]:
        """Ejecuta todas las reglas de detección"""
        problems = []
        
        problems.extend(self._check_low_margin_products())
        problems.extend(self._check_high_inventory())
        problems.extend(self._check_high_portfolio_risk())
        
        return problems
    
    def _check_low_margin_products(self) -> List[Dict]:
        """Detecta productos con margen negativo o muy bajo"""
        productos_margen = self.fact_ventas.groupby('producto_key').agg({
            'margen_pct': 'mean',
            'venta_neta_cop': 'sum'
        }).reset_index()
        
        low_margin = productos_margen[productos_margen['margen_pct'] < 5]
        
        problems = []
        for _, row in low_margin.iterrows():
            problems.append({
                'categoria': 'Ventas',
                'severidad': 'Alta' if row['margen_pct'] < 0 else 'Media',
                'descripcion': f"Producto {row['producto_key']} con margen crítico ({row['margen_pct']:.1f}%)",
                'impacto': f"Ventas afectadas: ${row['venta_neta_cop']:,.0f}",
                'recomendacion': 'Revisar estructura de costos y precios. Considerar descatalogar si no es estratégico.'
            })
        return problems
        
    def _check_high_inventory(self) -> List[Dict]:
        """Detecta exceso de inventario"""
        # Simplificado: Productos con mucho stock y pocas ventas recientes
        # (Lógica completa requeriría cruzar con ventas recientes)
        return [] # Placeholder para implementación completa
        
    def _check_high_portfolio_risk(self) -> List[Dict]:
        """Detecta clientes con alto riesgo de cartera"""
        cliente_mora = self.fact_cartera[self.fact_cartera['dias_mora'] > 90]
        
        problems = []
        if not cliente_mora.empty:
            total_mora_90 = cliente_mora['saldo_cop'].sum()
            problems.append({
                'categoria': 'Cartera',
                'severidad': 'Alta',
                'descripcion': f"Cartera vencida > 90 días detectada",
                'impacto': f"Saldo en riesgo: ${total_mora_90:,.0f}",
                'recomendacion': 'Iniciar gestión de cobro pre-jurídico. Suspender crédito a clientes afectados.'
            })
        return problems

if __name__ == "__main__":
    detector = ProblemDetector()
    problemas = detector.detect_problems()
    
    print(f"Se detectaron {len(problemas)} problemas potenciales:")
    for p in problemas:
        print(f"- [{p['severidad']}] {p['descripcion']}")
