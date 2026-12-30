@echo off
:: ============================================================
::  compile.bat — Compila la aplicación con PyInstaller
::  Ejecutar desde la raíz del proyecto
:: ============================================================

title Compilando PROfolio - Portfolio Profesional...
echo.
echo  ●  PROfolio — Compilación
echo  ──────────────────────────────
echo.

:: Verificar Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python no encontrado en PATH.
    echo         Instala Python 3.10+ desde https://python.org
    pause
    exit /b 1
)

:: Verificar / instalar dependencias
echo [1/4] Verificando dependencias...

:: Instalar todas las dependencias desde requirements.txt
pip install -r requirements.txt
if errorlevel 1 (
    echo [ERROR] Fallo al instalar dependencias desde requirements.txt
    pause
    exit /b 1
)

pip show pyinstaller >nul 2>&1
if errorlevel 1 (
    echo        Instalando PyInstaller...
    pip install pyinstaller
)

echo        OK
echo.

:: Limpiar build anterior
echo [2/4] Limpiando build anterior...
if exist "dist\PROfolio" rmdir /s /q "dist\PROfolio"
if exist "build\PROfolio" rmdir /s /q "build\PROfolio"
echo        OK
echo.

:: Compilar
echo [3/4] Compilando con PyInstaller...
echo.
python -m PyInstaller KnowledgeBase.spec --noconfirm

if errorlevel 1 (
    echo.
    echo [ERROR] La compilación falló. Revisa los mensajes anteriores.
    pause
    exit /b 1
)

echo.
echo [4/4] Verificando salida...
if exist "dist\PROfolio\PROfolio.exe" (
    echo.
    echo  ✓  Compilación exitosa
    echo     Ejecutable: dist\PROfolio\PROfolio.exe
    echo.
    echo  NOTA: La base de datos y evidencias se crearán junto
    echo        al ejecutable al ejecutar la aplicación.
    echo.
) else (
    echo [ERROR] No se encontró el ejecutable compilado.
)

pause
