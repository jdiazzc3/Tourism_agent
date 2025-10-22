# 🌟 Sistema de Agentes Turísticos de Cali - CaliAventuras

Un sistema inteligente de múltiples agentes construido con Google ADK (Agent Development Kit) que proporciona información turística verificada en tiempo real para Santiago de Cali, Colombia.

## 🏗️ Arquitectura del Sistema

### Componentes Principales

1. **🤖 Agentes Especializados (Google ADK)**
   - **Greeter Agent**: Agente de bienvenida y presentación
   - **Router Agent**: Clasificador de intenciones del usuario
   - **General Knowledge Agent**: Experto en información turística general
   - **Verification Agent**: Verificador de lugares en tiempo real con Google Places

2. **🧠 Sistema RAG (Retrieval-Augmented Generation)**
   - Procesamiento de documentos PDF y TXT
   - Generación de embeddings con `text-embedding-004`
   - Base de datos vectorial ChromaDB
   - Búsqueda semántica por categorías

3. **🔧 Herramientas (Tools)**
   - Integración con Google Places API
   - Verificación de estado operacional de lugares
   - Búsqueda geolocalizada

## 📁 Estructura del Proyecto

```
Tourism_agent/
├── __init__.py
├── .gitignore
├── requirements.txt
├── .env.example
├── README.md
│
├── 📄 Documentos fuente
├── ├── platos_tipicos.pdf
├── ├── imperdibles.pdf
├── ├── directorio_turistico.pdf
├── ├── turismo_naturaleza.pdf
├── └── general_info.txt
│
├── 🤖 Sistema de agentes
├── ├── agent.py (original)
├── ├── agents.py (nuevo sistema multi-agente)
├── ├── run.py (orquestador principal)
├── └── tools.py (herramientas Google Places)
│
└── 🗄️ Procesamiento de datos
    ├── process_data.py (script RAG)
    └── vector_db/ (base de datos vectorial - se genera automáticamente)
```

## 🚀 Instalación y Configuración

### 🌐 Opción 1: Google Cloud Shell (Recomendado para adk run)

```bash
# 1. Subir archivos a Cloud Shell
# 2. Ejecutar configuración automática
chmod +x setup_cloud_shell.sh && ./setup_cloud_shell.sh

# 3. Configurar API keys
cloudshell edit .env

# 4. Ejecutar con ADK
adk run
```

📖 **Guía completa**: [CLOUD_SHELL_GUIDE.md](CLOUD_SHELL_GUIDE.md)

### 💻 Opción 2: Instalación Local

📖 **Guía completa**: [CLOUD_SHELL_GUIDE.md](CLOUD_SHELL_GUIDE.md)

### 💻 Opción 2: Instalación Local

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

### 2. Configurar Variables de Entorno

```bash
# Copiar el archivo de ejemplo
copy .env.example .env

# Editar .env con tus API keys
notepad .env
```

Necesitas obtener:
- **Google AI API Key**: https://aistudio.google.com/app/apikey
- **Google Places API Key**: https://console.developers.google.com/ (habilita Places API)

### 3. Procesar Documentos (RAG)

```bash
# Generar la base de datos vectorial
python process_data.py
```

Este script:
- ✅ Lee todos los PDF y TXT
- ✅ Extrae y categoriza el contenido
- ✅ Genera embeddings con Google AI
- ✅ Crea la base de datos vectorial en `./vector_db/`

### 4. Ejecutar el Sistema

```bash
# Modo conversación interactiva
python run.py

# Modo ejemplos de demostración
python run.py --examples
```

## 🎯 Flujo de Funcionamiento

### Secuencia de Agentes

```mermaid
graph TD
    A[Usuario] --> B[Greeter Agent]
    B --> C[Router Agent]
    C --> D{Clasificación}
    D -->|comida/salsa/turismo| E[General Knowledge Agent]
    D -->|verificacion_lugar| F[Verification Agent]
    E --> G[RAG Search]
    F --> H[RAG Search + Google Places]
    G --> I[Respuesta Final]
    H --> I
```

### Categorías de Intención

- **`comida`**: Restaurantes, platos típicos, gastronomía
- **`salsa`**: Academias de salsa, escuelas de baile
- **`turismo_general`**: Lugares turísticos, atracciones
- **`verificacion_lugar`**: Verificar existencia/estado de lugares específicos
- **`informacion_general`**: Datos básicos de la ciudad

## 💡 Ejemplos de Uso

### Consultas de Comida
```
Usuario: "¿Dónde puedo comer sancocho en Cali?"
Sistema: [Busca en categoría 'comida' + proporciona recomendaciones]
```

### Verificación de Lugares
```
Usuario: "¿Está abierto el restaurante Andrés Carne de Res?"
Sistema: [Busca en BD + verifica con Google Places + estado actual]
```

### Academias de Salsa
```
Usuario: "¿Dónde puedo aprender salsa?"
Sistema: [Busca en categoría 'salsa' + lista academias disponibles]
```

## 🔧 APIs y Herramientas

### Google Places Integration

La función `verify_location_status()` en `tools.py` realiza:

1. **Find Place**: Busca el lugar por nombre en Cali
2. **Place Details**: Obtiene información detallada
3. **Status Mapping**: Mapea estados de Google a nuestro formato

#### Respuestas de Estado

```python
{
    "status": "OPERATIONAL",      # Abierto y funcionando
    "name": "Nombre del lugar",
    "rating": 4.5,
    "address": "Dirección completa",
    "phone": "+57 602 xxx xxxx"
}

{
    "status": "CLOSED_PERMANENTLY",  # Cerrado permanentemente
    "name": "Nombre del lugar"
}

{
    "status": "NOT_FOUND",          # No encontrado
    "message": "Descripción del error"
}
```

## 🗄️ Base de Datos Vectorial

### Estructura ChromaDB

- **Colección**: `tourism_data`
- **Metadatos por fragmento**:
  ```python
  {
      'category': 'comida',
      'source_file': 'platos_tipicos.pdf',
      'chunk_index': 0
  }
  ```
- **Búsqueda**: Por similitud semántica + filtros de categoría

### Categorización Automática

| Archivo | Categoría Asignada |
|---------|-------------------|
| `platos_tipicos.pdf` | `comida` |
| `imperdibles.pdf` | `turismo_general` |
| `directorio_turistico.pdf` | `salsa` |
| `turismo_naturaleza.pdf` | `turismo_naturaleza` |
| `general_info.txt` | `informacion_general` |

## 🧪 Testing y Desarrollo

### Probar Componentes Individuales

```bash
# Probar procesamiento de datos
python process_data.py

# Probar herramientas Google Places
python tools.py

# Probar agentes individualmente
python agents.py
```

### Logs y Debugging

El sistema proporciona logs detallados:
- 🎯 Intención detectada por el router
- 🔍 Búsquedas en la base de datos vectorial
- ✅ Resultados de verificación de Google Places

## 🔒 Configuración de Seguridad

### Variables de Entorno

- Nunca subas las API keys al repositorio
- Usa el archivo `.env` (incluido en `.gitignore`)
- Rota las API keys periódicamente

### Rate Limiting

- El sistema incluye pausas automáticas para evitar rate limiting
- Google Places: ~0.1s entre llamadas
- Google AI: Manejo automático de límites

## 🚨 Solución de Problemas

### Error: "Import google.adk could not be resolved"

```bash
# Instalar/actualizar Google ADK
pip install --upgrade google-adk
```

### Error: "GOOGLE_API_KEY not found"

1. Verifica que existe el archivo `.env`
2. Confirma que la API key es válida
3. Reinicia el terminal después de configurar

### Error: "No se encontraron archivos PDF"

1. Confirma que los archivos PDF están en el directorio raíz
2. Ejecuta `python process_data.py` para procesar documentos

### Error: "vector_db not found"

```bash
# Regenerar la base de datos vectorial
python process_data.py
```

## 🎓 Próximas Mejoras

- [ ] Integración con más APIs de lugares (Foursquare, Yelp)
- [ ] Sistema de recomendaciones personalizado
- [ ] Soporte para múltiples idiomas
- [ ] Interfaz web con Streamlit/Flask
- [ ] Cache inteligente para consultas frecuentes
- [ ] Análisis de sentimientos en reseñas

## 📝 Licencia

Proyecto educativo para Google Hackathon. Uso libre para fines académicos.

---

**Desarrollado con ❤️ para promocionar el turismo en Cali, Colombia** 🇨🇴