"""
=====================================================
ROADMAP DE SOLUCIONES - ANDINA BUSINESS INTELLIGENCE
=====================================================
Generación de plan de acción estratégico
=====================================================
"""

from typing import List, Dict

class SolutionsRoadmap:
    """Generador de roadmap estratégico"""
    
    def generate_roadmap(self, problems: List[Dict]) -> List[Dict]:
        """Genera un plan de acción basado en problemas detectados"""
        roadmap = []
        
        # Estrategias predefinidas
        strategies = {
            'Ventas': {
                'Corto Plazo': 'Promociones flash para inventario lento',
                'Mediano Plazo': 'Reentrenamiento de fuerza de ventas',
                'Largo Plazo': 'Desarrollo de nuevos canales digitales'
            },
            'Cartera': {
                'Corto Plazo': 'Campaña intensiva de recuperación',
                'Mediano Plazo': 'Implementación de scoring de crédito automático',
                'Largo Plazo': 'Seguro de crédito comercial'
            },
            'Inventario': {
                'Corto Plazo': 'Liquidación de obsoletos',
                'Mediano Plazo': 'Optimización de puntos de reorden',
                'Largo Plazo': 'Implementación de VMI con proveedores'
            }
        }
        
        # Agrupar problemas por categoría
        categories = set(p['categoria'] for p in problems)
        
        for cat in categories:
            if cat in strategies:
                roadmap.append({
                    'Categoria': cat,
                    'Fase': '1. Inmediato (0-30 días)',
                    'Accion': strategies[cat]['Corto Plazo'],
                    'KPI': 'Recuperación de flujo de caja'
                })
                roadmap.append({
                    'Categoria': cat,
                    'Fase': '2. Táctico (30-90 días)',
                    'Accion': strategies[cat]['Mediano Plazo'],
                    'KPI': 'Mejora en márgenes/rotación'
                })
                
        return roadmap

if __name__ == "__main__":
    # Test simple
    test_problems = [{'categoria': 'Ventas'}, {'categoria': 'Cartera'}]
    roadmap = SolutionsRoadmap().generate_roadmap(test_problems)
    for step in roadmap:
        print(step)
