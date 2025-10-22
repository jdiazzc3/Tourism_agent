# 🚀 Guía Rápida de Instalación y Uso

## ⚡ Instalación Rápida (Windows)

1. **Ejecutar instalador automático:**
   ```cmd
   install.bat
   ```

2. **Configurar API keys en `.env`:**
   ```
   GOOGLE_API_KEY=tu_api_key_aqui
   GOOGLE_PLACES_API_KEY=tu_places_api_key_aqui
   ```

3. **Procesar documentos:**
   ```cmd
   python process_data.py
   ```

4. **Ejecutar sistema:**
   ```cmd
   python run.py
   ```

## 🔧 Instalación Manual

```bash
# 1. Instalar dependencias
pip install -r requirements.txt

# 2. Configurar entorno
copy .env.example .env
# Editar .env con tus API keys

# 3. Procesar datos
python process_data.py

# 4. Ejecutar
python run.py
```

## 🧪 Testing

```bash
# Test rápido
python test_system.py --quick

# Test completo
python test_system.py
```

## 📝 Obtener API Keys

### Google AI API Key
1. Ve a [Google AI Studio](https://aistudio.google.com/app/apikey)
2. Crea una nueva API key
3. Cópiala al archivo `.env`

### Google Places API Key
1. Ve a [Google Cloud Console](https://console.developers.google.com/)
2. Crea un proyecto o selecciona uno existente
3. Habilita la API de Places
4. Crea credenciales (API Key)
5. Cópiala al archivo `.env`

## 🎯 Ejemplos de Uso

### Consultas Típicas
- "¿Dónde puedo comer sancocho en Cali?"
- "¿Está abierto el restaurante Andrés Carne de Res?"
- "¿Dónde puedo aprender salsa?"
- "¿Qué lugares turísticos me recomiendas?"

### Comandos del Sistema
- `python run.py` - Modo interactivo
- `python run.py --examples` - Ejecutar ejemplos
- `python test_system.py` - Verificar sistema

## 🐛 Solución de Problemas

### Error: "Import google.adk could not be resolved"
```bash
pip install --upgrade google-adk
```

### Error: "GOOGLE_API_KEY not found"
- Verifica que el archivo `.env` existe
- Confirma que las API keys están configuradas correctamente

### Error: "vector_db not found"
```bash
python process_data.py
```

## 📁 Estructura de Archivos

```
Tourism_agent/
├── run.py              # 🎯 Archivo principal
├── agents.py           # 🤖 Definición de agentes
├── tools.py            # 🔧 Herramientas Google Places
├── process_data.py     # 📊 Procesamiento RAG
├── test_system.py      # 🧪 Testing
├── setup.py           # 🔧 Configuración automática
├── install.bat        # ⚡ Instalador Windows
├── .env.example       # 📝 Plantilla de configuración
└── README.md          # 📖 Documentación completa
```

## 💡 Tips

1. **Primera vez:** Ejecuta `python test_system.py --quick` antes de usar
2. **Desarrollo:** Usa `python agents.py` para probar agentes individuales
3. **Debugging:** Revisa los logs en la consola para diagnosticar problemas
4. **Rendimiento:** La base de datos vectorial se carga una vez al inicio

¡Listo! 🎉