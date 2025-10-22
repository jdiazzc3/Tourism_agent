#!/bin/bash

# Script de inicialización para Google Cloud Shell
# Este script prepara el entorno para ejecutar con 'adk run'

echo "🌟 Configurando Sistema de Agentes Turísticos de Cali para Google Cloud Shell"
echo "=================================================================="

# Verificar si estamos en Google Cloud Shell
if [ -n "$CLOUD_SHELL" ]; then
    echo "✅ Ejecutándose en Google Cloud Shell"
else
    echo "⚠️  No se detectó Google Cloud Shell. Continuando..."
fi

# Instalar dependencias
echo "📦 Instalando dependencias..."
pip3 install --user -r requirements.txt

# Configurar variables de entorno
echo "🔧 Configurando variables de entorno..."

if [ ! -f .env ]; then
    cp .env.example .env
    echo "✅ Archivo .env creado desde .env.example"
    echo "⚠️  IMPORTANTE: Configura tus API keys en el archivo .env"
else
    echo "✅ Archivo .env ya existe"
fi

# Verificar API keys
if grep -q "tu_.*_api_key_aqui" .env; then
    echo "❌ Las API keys no están configuradas en .env"
    echo "Por favor, edita el archivo .env con tus API keys:"
    echo "  GOOGLE_API_KEY=tu_api_key_real"
    echo "  GOOGLE_PLACES_API_KEY=tu_places_api_key_real"
    echo ""
    echo "Para obtener las API keys:"
    echo "  - Google AI: https://aistudio.google.com/app/apikey"
    echo "  - Google Places: https://console.developers.google.com/"
    read -p "Presiona Enter cuando hayas configurado las API keys..."
fi

# Verificar si existen archivos PDF
echo "📄 Verificando archivos de datos..."
pdf_count=$(find . -name "*.pdf" | wc -l)
if [ $pdf_count -gt 0 ]; then
    echo "✅ Encontrados $pdf_count archivos PDF"
else
    echo "⚠️  No se encontraron archivos PDF. El sistema funcionará con conocimiento limitado."
fi

# Procesar datos si es necesario
if [ ! -d "vector_db" ]; then
    echo "🗄️ Procesando documentos para crear base de datos vectorial..."
    if python3 process_data.py; then
        echo "✅ Base de datos vectorial creada exitosamente"
    else
        echo "⚠️  Error procesando datos. El sistema funcionará sin RAG."
    fi
else
    echo "✅ Base de datos vectorial ya existe"
fi

# Verificar que el agente está configurado correctamente
echo "🤖 Verificando configuración del agente..."
if python3 -c "from agent import root_agent; print(f'Agente {root_agent.name} configurado correctamente')"; then
    echo "✅ Agente configurado correctamente"
else
    echo "❌ Error en la configuración del agente"
    exit 1
fi

# Mostrar instrucciones finales
echo ""
echo "🎉 ¡Configuración completada!"
echo ""
echo "📋 Para ejecutar el sistema:"
echo "  adk run"
echo ""
echo "📋 O ejecuta el sistema local:"
echo "  python3 run.py"
echo ""
echo "🧪 Para probar el sistema:"
echo "  python3 test_system.py --quick"
echo ""
echo "💡 Tips para Google Cloud Shell:"
echo "  - Usa 'adk run' para la experiencia completa de ADK"
echo "  - Las sesiones expiran después de inactividad"
echo "  - Los archivos persisten entre sesiones"
echo ""