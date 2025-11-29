# 🚀 Guía de Despliegue - Andina BI

## Opción 1: GitHub Pages (Recomendado)

### Paso 1: Subir a GitHub

```bash
# Inicializar repositorio Git
git init

# Agregar todos los archivos
git add .

# Hacer commit inicial
git commit -m "Initial commit: Andina BI Dashboard"

# Crear repositorio en GitHub (ve a github.com/new)
# Luego conecta tu repositorio local:
git remote add origin https://github.com/TU_USUARIO/andina-bi.git
git branch -M main
git push -u origin main
```

### Paso 2: Activar GitHub Pages

1. Ve a tu repositorio en GitHub
2. Click en **Settings** (Configuración)
3. En el menú lateral, click en **Pages**
4. En "Source", selecciona **main** branch
5. En "Folder", selecciona **/ (root)**
6. Click en **Save**

### Paso 3: Acceder a tu sitio

Tu dashboard estará disponible en:
```
https://TU_USUARIO.github.io/andina-bi/
```

El dashboard principal:
```
https://TU_USUARIO.github.io/andina-bi/dashboard/index.html
```

---

## Opción 2: Netlify (Alternativa con CI/CD)

### Despliegue rápido:

1. Ve a [netlify.com](https://netlify.com)
2. Click en "Add new site" → "Import an existing project"
3. Conecta tu repositorio de GitHub
4. Netlify detectará automáticamente que es un sitio estático
5. Click en "Deploy"

Tu sitio estará en: `https://nombre-aleatorio.netlify.app`

---

## Opción 3: Vercel

```bash
# Instalar Vercel CLI
npm install -g vercel

# Desde la carpeta del proyecto
vercel

# Seguir las instrucciones en pantalla
```

---

## 📝 Notas Importantes

### Para GitHub Pages:

- **IMPORTANTE**: Los datos del dashboard son simulados (dummy data)
- Para datos reales, necesitarías:
  1. Un backend API (Node.js, Python Flask, etc.)
  2. Una base de datos (PostgreSQL, MySQL, etc.)
  3. Modificar `dashboard.js` para hacer fetch a la API

### Archivos que se publicarán:

✅ Dashboard interactivo (`/dashboard/index.html`)
✅ Hub principal (`/index.html`)
✅ Reportes financieros (`/output/financial_report.html`)
✅ Documentación (`/docs/`)

❌ Scripts Python (no se ejecutarán en GitHub Pages)
❌ Archivos CSV (son estáticos, no se actualizarán)

---

## 🔒 Consideraciones de Seguridad

Si tus datos son sensibles:

1. **NO** subas archivos CSV con datos reales
2. Usa un repositorio **privado** en GitHub
3. Considera usar autenticación (GitHub Pages no soporta auth nativa)
4. Para producción, usa un servicio con autenticación como:
   - Vercel con password protection
   - Netlify con Identity
   - Azure Static Web Apps con Azure AD

---

## 🛠️ Actualizar el sitio

Cada vez que hagas cambios:

```bash
git add .
git commit -m "Descripción de cambios"
git push
```

GitHub Pages se actualizará automáticamente en 1-2 minutos.
