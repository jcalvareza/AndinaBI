"""
=====================================================
CONVERSOR DOCUMENTACIÓN - ANDINA BI
=====================================================
Convierte archivos Markdown a HTML con estilos modernos
=====================================================
"""

import markdown
import os
from pathlib import Path

# Template HTML con estilos modernos (Glassmorphism/Clean)
TEMPLATE = """
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title} | Andina BI</title>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap" rel="stylesheet">
    <style>
        :root {{
            --primary: #2563eb;
            --text: #1e293b;
            --bg: #f8fafc;
            --card-bg: #ffffff;
        }}
        body {{
            font-family: 'Inter', sans-serif;
            line-height: 1.6;
            color: var(--text);
            background-color: var(--bg);
            margin: 0;
            padding: 40px 20px;
        }}
        .container {{
            max-width: 900px;
            margin: 0 auto;
            background: var(--card-bg);
            padding: 60px;
            border-radius: 16px;
            box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
        }}
        h1 {{
            font-size: 2.5rem;
            font-weight: 800;
            color: #0f172a;
            margin-bottom: 1.5rem;
            padding-bottom: 1rem;
            border-bottom: 2px solid #e2e8f0;
        }}
        h2 {{
            font-size: 1.8rem;
            font-weight: 700;
            color: #334155;
            margin-top: 3rem;
            margin-bottom: 1rem;
        }}
        h3 {{
            font-size: 1.4rem;
            font-weight: 600;
            color: #475569;
            margin-top: 2rem;
        }}
        p {{
            margin-bottom: 1.2rem;
            font-size: 1.05rem;
        }}
        ul, ol {{
            margin-bottom: 1.5rem;
            padding-left: 1.5rem;
        }}
        li {{
            margin-bottom: 0.5rem;
        }}
        code {{
            background: #f1f5f9;
            padding: 0.2em 0.4em;
            border-radius: 4px;
            font-family: 'Monaco', 'Consolas', monospace;
            font-size: 0.9em;
            color: #0f172a;
        }}
        pre {{
            background: #1e293b;
            color: #f8fafc;
            padding: 1.5rem;
            border-radius: 8px;
            overflow-x: auto;
            margin-bottom: 1.5rem;
        }}
        pre code {{
            background: transparent;
            padding: 0;
            color: inherit;
        }}
        blockquote {{
            border-left: 4px solid var(--primary);
            margin: 1.5rem 0;
            padding: 1rem 1.5rem;
            background: #eff6ff;
            border-radius: 0 8px 8px 0;
            color: #1e40af;
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
            margin: 2rem 0;
        }}
        th, td {{
            padding: 0.75rem;
            border: 1px solid #e2e8f0;
            text-align: left;
        }}
        th {{
            background: #f8fafc;
            font-weight: 600;
        }}
        a {{
            color: var(--primary);
            text-decoration: none;
        }}
        a:hover {{
            text-decoration: underline;
        }}
        .back-link {{
            display: inline-block;
            margin-bottom: 2rem;
            color: #64748b;
            font-weight: 500;
        }}
        .back-link:hover {{
            color: var(--primary);
            text-decoration: none;
        }}
    </style>
</head>
<body>
    <div class="container">
        <a href="/" class="back-link">← Volver al Hub</a>
        {content}
    </div>
</body>
</html>
"""

def convert_file(input_path, output_path, title):
    """Convierte un archivo MD a HTML"""
    try:
        with open(input_path, 'r', encoding='utf-8') as f:
            text = f.read()
            
        # Convertir Markdown a HTML
        html_content = markdown.markdown(
            text, 
            extensions=['tables', 'fenced_code', 'nl2br']
        )
        
        # Insertar en template
        final_html = TEMPLATE.format(title=title, content=html_content)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(final_html)
            
        print(f"[OK] Convertido: {input_path} -> {output_path}")
        return True
    except Exception as e:
        print(f"[ERROR] Error convirtiendo {input_path}: {str(e)}")
        return False

def main():
    base_dir = Path('.')
    
    # Archivos a convertir
    files = [
        {
            'input': base_dir / 'docs/executive_summary.md',
            'output': base_dir / 'docs/executive_summary.html',
            'title': 'Resumen Ejecutivo'
        },
        {
            'input': base_dir / 'docs/data_dictionary.md',
            'output': base_dir / 'docs/data_dictionary.html',
            'title': 'Diccionario de Datos'
        },
        {
            'input': base_dir / 'README.md',
            'output': base_dir / 'README.html',
            'title': 'Documentación Técnica'
        }
    ]
    
    print("Iniciando conversión de documentación...")
    for f in files:
        if f['input'].exists():
            convert_file(f['input'], f['output'], f['title'])
        else:
            print(f"Advertencia: No se encontró {f['input']}")

if __name__ == "__main__":
    main()
