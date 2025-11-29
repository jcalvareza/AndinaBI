@echo off
echo ================================================
echo   ACTUALIZANDO PROYECTO EN GITHUB
echo ================================================
echo.

echo Ingresa un mensaje para describir los cambios:
set /p mensaje="Mensaje: "

echo.
echo [1/3] Agregando cambios...
git add .

echo.
echo [2/3] Creando commit...
git commit -m "%mensaje%"

echo.
echo [3/3] Subiendo a GitHub...
git push

echo.
echo ================================================
echo   ACTUALIZADO!
echo ================================================
echo.
echo Tu sitio se actualizara en 1-2 minutos en:
echo https://jcalvareza.github.io/AndinaBI/
echo.
pause
