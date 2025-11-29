@echo off
echo ================================================
echo   SUBIENDO PROYECTO ANDINA BI A GITHUB
echo ================================================
echo.

echo [1/5] Agregando archivos al repositorio...
git add .

echo.
echo [2/5] Creando commit inicial...
git commit -m "Initial commit: Andina BI Dashboard completo con analytics y reportes"

echo.
echo [3/5] Conectando con GitHub...
git remote add origin https://github.com/jcalvareza/AndinaBI.git

echo.
echo [4/5] Configurando rama principal...
git branch -M main

echo.
echo [5/5] Subiendo codigo a GitHub...
git push -u origin main

echo.
echo ================================================
echo   COMPLETADO!
echo ================================================
echo.
echo Tu proyecto estara disponible en:
echo https://github.com/jcalvareza/AndinaBI
echo.
echo Para activar GitHub Pages:
echo 1. Ve a: https://github.com/jcalvareza/AndinaBI/settings/pages
echo 2. En "Branch" selecciona: main
echo 3. En "Folder" selecciona: / (root)
echo 4. Click en Save
echo.
echo Tu dashboard estara en:
echo https://jcalvareza.github.io/AndinaBI/
echo.
pause
