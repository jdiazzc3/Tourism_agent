# 🌟 Guía para Google Cloud Shell - Sistema de Agentes Turísticos de Cali

## ⚡ Configuración Rápida en Google Cloud Shell

### 1. Subir Archivos
```bash
# Si tienes el código localmente, súbelo usando:
# - Cloud Shell Editor: Arrastra y suelta la carpeta
# - Git: git clone tu_repositorio
# - gcloud: gcloud storage cp
```

### 2. Ejecutar Configuración Automática
```bash
# Hacer el script ejecutable
chmod +x setup_cloud_shell.sh

# Ejecutar configuración
./setup_cloud_shell.sh
```

### 3. Configurar API Keys
```bash
# Editar archivo de entorno
cloudshell edit .env

# Agregar tus API keys:
GOOGLE_API_KEY=tu_api_key_aqui
GOOGLE_PLACES_API_KEY=tu_places_api_key_aqui
```

### 4. Ejecutar con ADK
```bash
# Usar el comando oficial de ADK
adk run

# O ejecutar directamente
python3 agent.py
```

## 🔑 Obtener API Keys

### Google AI API Key
1. Ve a [Google AI Studio](https://aistudio.google.com/app/apikey)
2. Inicia sesión con tu cuenta de Google
3. Crea una nueva API key
4. Cópiala al archivo `.env`

### Google Places API Key
1. Ve a [Google Cloud Console](https://console.cloud.google.com/)
2. Selecciona tu proyecto o crea uno nuevo
3. Habilita la **Places API**
4. Ve a **APIs & Services > Credentials**
5. Crea una **API Key**
6. Cópiala al archivo `.env`

## 🛠️ Comandos Útiles en Cloud Shell

### Verificar Configuración
```bash
# Test rápido del sistema
python3 test_system.py --quick

# Ver archivos disponibles
ls -la *.pdf *.txt

# Verificar base de datos vectorial
ls -la vector_db/
```

### Ejecutar Diferentes Modos
```bash
# Modo ADK (recomendado)
adk run

# Modo local interactivo
python3 run.py

# Modo ejemplos de demostración
python3 run.py --examples

# Solo agente principal
python3 -c "from agent import root_agent; print(root_agent.run('Hola, háblame de Cali'))"
```

### Debugging
```bash
# Ver logs detallados
python3 -c "
import os
print('GOOGLE_API_KEY:', 'Configurada' if os.getenv('GOOGLE_API_KEY') else 'No configurada')
print('GOOGLE_PLACES_API_KEY:', 'Configurada' if os.getenv('GOOGLE_PLACES_API_KEY') else 'No configurada')
"

# Probar importaciones
python3 -c "
try:
    from google.adk.agents.llm_agent import Agent
    print('✅ Google ADK disponible')
except ImportError as e:
    print('❌ Error ADK:', e)
"
```

## 🌐 Características Específicas de Cloud Shell

### Ventajas
- ✅ **ADK preinstalado** - No necesitas instalar ADK manualmente
- ✅ **Acceso a Google APIs** - Integración nativa con servicios de Google
- ✅ **Persistencia** - Los archivos se mantienen entre sesiones
- ✅ **Recursos gratuitos** - Cómputo gratuito por sesión

### Limitaciones
- ⏰ **Timeout de sesión** - Se desconecta después de inactividad
- 💾 **Almacenamiento limitado** - Espacio de disco limitado
- 🔒 **Sin sudo** - Algunas instalaciones pueden estar restringidas

### Optimizaciones
```bash
# Instalar dependencias en directorio local
pip3 install --user -r requirements.txt

# Usar variables de entorno para configuración
export GOOGLE_API_KEY="tu_api_key"
export GOOGLE_PLACES_API_KEY="tu_places_api_key"

# Verificar que Cloud Shell puede acceder a archivos
cloudshell get-web-preview-url --port 8080
```

## 🎯 Flujo Típico de Uso

1. **Primera vez:**
   ```bash
   ./setup_cloud_shell.sh
   # Configurar API keys en .env
   adk run
   ```

2. **Sesiones posteriores:**
   ```bash
   # Verificar que las variables están configuradas
   source .env
   adk run
   ```

3. **Desarrollo:**
   ```bash
   # Hacer cambios en agent.py
   cloudshell edit agent.py
   
   # Probar cambios
   python3 test_system.py --quick
   
   # Ejecutar
   adk run
   ```

## 🚨 Solución de Problemas Comunes

### Error: "adk command not found"
```bash
# Instalar ADK manualmente
pip3 install --user google-adk
export PATH=$PATH:~/.local/bin
```

### Error: "Module not found"
```bash
# Reinstalar dependencias
pip3 install --user -r requirements.txt

# Verificar instalación
python3 -c "import google.adk; print('ADK OK')"
```

### Error: "API Key not configured"
```bash
# Verificar archivo .env
cat .env

# Configurar manualmente
export GOOGLE_API_KEY="tu_api_key_aqui"
```

### Error: "Permission denied"
```bash
# Hacer archivos ejecutables
chmod +x *.sh

# Usar Python explícitamente
python3 agent.py
```

## 📱 Interfaz Web (Opcional)

Si quieres una interfaz web en Cloud Shell:

```bash
# Instalar Streamlit
pip3 install --user streamlit

# Crear interfaz simple
cat > web_interface.py << 'EOF'
import streamlit as st
from agent import root_agent

st.title("🌟 CaliAventuras - Guía Turístico IA")
user_input = st.text_input("Pregúntame sobre Cali:")
if user_input:
    response = root_agent.run(user_input)
    st.write(response)
EOF

# Ejecutar interfaz web
streamlit run web_interface.py --server.port 8080
```

## ✅ Checklist de Verificación

- [ ] Archivos subidos a Cloud Shell
- [ ] `./setup_cloud_shell.sh` ejecutado sin errores
- [ ] API keys configuradas en `.env`
- [ ] `adk run` funciona sin errores
- [ ] El agente responde correctamente
- [ ] Herramientas de Places funcionan (opcional)

¡Listo para usar en Google Cloud Shell! 🚀