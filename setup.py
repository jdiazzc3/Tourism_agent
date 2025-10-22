"""
Script de configuración automatizada para el Sistema de Agentes Turísticos de Cali.
Ejecutar una sola vez después de clonar el proyecto.
"""

import os
import sys
import subprocess
from pathlib import Path

def print_step(step_num, description):
    """Imprimir paso con formato."""
    print(f"\n🔧 Paso {step_num}: {description}")
    print("-" * 50)

def check_python_version():
    """Verificar versión de Python."""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print("❌ Error: Se requiere Python 3.8 o superior")
        print(f"Versión actual: {version.major}.{version.minor}")
        return False
    print(f"✅ Python {version.major}.{version.minor} detectado")
    return True

def install_requirements():
    """Instalar dependencias desde requirements.txt."""
    try:
        print("📦 Instalando dependencias...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ Dependencias instaladas correctamente")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error instalando dependencias: {e}")
        return False

def setup_env_file():
    """Configurar archivo .env si no existe."""
    env_file = Path(".env")
    env_example = Path(".env.example")
    
    if env_file.exists():
        print("✅ Archivo .env ya existe")
        return True
    
    if env_example.exists():
        # Copiar .env.example a .env
        try:
            with open(env_example, 'r') as f:
                content = f.read()
            
            with open(env_file, 'w') as f:
                f.write(content)
            
            print("✅ Archivo .env creado desde .env.example")
            print("⚠️  IMPORTANTE: Edita el archivo .env con tus API keys antes de continuar")
            return True
        except Exception as e:
            print(f"❌ Error creando .env: {e}")
            return False
    else:
        print("❌ No se encontró .env.example")
        return False

def check_pdf_files():
    """Verificar que existen los archivos PDF necesarios."""
    required_files = [
        "platos_tipicos.pdf",
        "imperdibles.pdf", 
        "directorio_turistico.pdf",
        "turismo_naturaleza.pdf",
        "general_info.txt"
    ]
    
    missing_files = []
    for file in required_files:
        if not Path(file).exists():
            missing_files.append(file)
    
    if missing_files:
        print("⚠️  Archivos faltantes:")
        for file in missing_files:
            print(f"   - {file}")
        print("Nota: Algunos archivos están duplicados en la lista del workspace")
        return len(missing_files) < len(required_files)  # Permitir si al menos algunos existen
    else:
        print("✅ Todos los archivos fuente encontrados")
        return True

def create_gitignore():
    """Crear archivo .gitignore si no existe."""
    gitignore_content = """# Environment variables
.env

# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
env/
venv/
ENV/
.venv/

# Vector database
vector_db/
*.index

# IDE
.vscode/
.idea/
*.swp
*.swo

# OS
.DS_Store
Thumbs.db

# Logs
*.log
"""
    
    gitignore_file = Path(".gitignore")
    if not gitignore_file.exists():
        try:
            with open(gitignore_file, 'w') as f:
                f.write(gitignore_content)
            print("✅ Archivo .gitignore creado")
        except Exception as e:
            print(f"❌ Error creando .gitignore: {e}")
    else:
        print("✅ Archivo .gitignore ya existe")

def show_next_steps():
    """Mostrar próximos pasos al usuario."""
    print("\n🎉 ¡Configuración completada!")
    print("\n📋 Próximos pasos:")
    print("1. Edita el archivo .env con tus API keys:")
    print("   - GOOGLE_API_KEY (obtén en: https://aistudio.google.com/app/apikey)")
    print("   - GOOGLE_PLACES_API_KEY (obtén en: https://console.developers.google.com/)")
    print("\n2. Procesa los documentos:")
    print("   python process_data.py")
    print("\n3. Ejecuta el sistema:")
    print("   python run.py")
    print("\n4. O ejecuta ejemplos de demostración:")
    print("   python run.py --examples")

def main():
    """Función principal de configuración."""
    print("🌟 Configuración del Sistema de Agentes Turísticos de Cali")
    print("=" * 60)
    
    # Verificar Python
    print_step(1, "Verificando versión de Python")
    if not check_python_version():
        return
    
    # Instalar dependencias
    print_step(2, "Instalando dependencias")
    if not install_requirements():
        print("⚠️  Puedes intentar instalar manualmente con: pip install -r requirements.txt")
    
    # Configurar .env
    print_step(3, "Configurando archivo de entorno")
    setup_env_file()
    
    # Verificar archivos PDF
    print_step(4, "Verificando archivos fuente")
    check_pdf_files()
    
    # Crear .gitignore
    print_step(5, "Configurando Git")
    create_gitignore()
    
    # Mostrar próximos pasos
    show_next_steps()

if __name__ == "__main__":
    main()