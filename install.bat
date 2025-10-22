@echo off
echo ========================================
echo Sistema de Agentes Turisticos de Cali
echo ========================================
echo.

echo 🔧 Paso 1: Instalando dependencias...
pip install -r requirements.txt

echo.
echo 📝 Paso 2: Configurando entorno...
if not exist .env (
    copy .env.example .env
    echo ✅ Archivo .env creado
    echo ⚠️  EDITA el archivo .env con tus API keys antes de continuar
) else (
    echo ✅ Archivo .env ya existe
)

echo.
echo 📄 Paso 3: Verificando archivos...
echo Archivos PDF encontrados:
dir *.pdf /b 2>nul
if errorlevel 1 (
    echo ⚠️  No se encontraron archivos PDF
) else (
    echo ✅ Archivos PDF disponibles
)

echo.
echo 🎯 Próximos pasos:
echo 1. Edita .env con tus API keys
echo 2. Ejecuta: python process_data.py
echo 3. Ejecuta: python run.py
echo.
pause