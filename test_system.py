"""
Script de testing integral para verificar que todos los componentes 
del sistema de agentes turísticos funcionen correctamente.
"""

import os
import sys
from pathlib import Path
from dotenv import load_dotenv

# Cargar variables de entorno
load_dotenv()

def test_environment():
    """Probar configuración del entorno."""
    print("🔧 Probando configuración del entorno...")
    
    # Verificar API keys
    google_api_key = os.getenv('GOOGLE_API_KEY')
    places_api_key = os.getenv('GOOGLE_PLACES_API_KEY')
    
    if not google_api_key:
        print("❌ GOOGLE_API_KEY no configurada")
        return False
    else:
        print("✅ GOOGLE_API_KEY configurada")
    
    if not places_api_key:
        print("⚠️  GOOGLE_PLACES_API_KEY no configurada (funcionalidad limitada)")
    else:
        print("✅ GOOGLE_PLACES_API_KEY configurada")
    
    return True

def test_imports():
    """Probar que todas las importaciones funcionen."""
    print("\n📦 Probando importaciones...")
    
    try:
        import google.generativeai as genai
        print("✅ google.generativeai")
    except ImportError as e:
        print(f"❌ google.generativeai: {e}")
        return False
    
    try:
        import chromadb
        print("✅ chromadb")
    except ImportError as e:
        print(f"❌ chromadb: {e}")
        return False
    
    try:
        import PyPDF2
        print("✅ PyPDF2")
    except ImportError as e:
        print(f"❌ PyPDF2: {e}")
        return False
    
    try:
        from google.adk.agents.llm_agent import Agent
        print("✅ google.adk")
    except ImportError as e:
        print(f"❌ google.adk: {e}")
        print("   Intenta: pip install --upgrade google-adk")
        return False
    
    return True

def test_data_processor():
    """Probar el procesador de datos."""
    print("\n🗄️ Probando procesador de datos...")
    
    try:
        from process_data import DataProcessor
        
        google_api_key = os.getenv('GOOGLE_API_KEY')
        if not google_api_key:
            print("❌ No se puede probar sin GOOGLE_API_KEY")
            return False
        
        processor = DataProcessor(google_api_key)
        print("✅ DataProcessor inicializado")
        
        # Probar generación de embeddings
        test_text = "Cali es una ciudad hermosa"
        embedding = processor.generate_embedding(test_text)
        
        if embedding and len(embedding) > 0:
            print("✅ Generación de embeddings funcional")
        else:
            print("❌ Error generando embeddings")
            return False
        
        return True
        
    except Exception as e:
        print(f"❌ Error en DataProcessor: {e}")
        return False

def test_google_places():
    """Probar integración con Google Places."""
    print("\n📍 Probando Google Places API...")
    
    try:
        from tools import GooglePlacesTool, verify_location_status
        
        places_api_key = os.getenv('GOOGLE_PLACES_API_KEY')
        if not places_api_key:
            print("⚠️  GOOGLE_PLACES_API_KEY no configurada - saltando test")
            return True
        
        # Probar herramienta directamente
        result = verify_location_status("Restaurante Andrés Carne de Res")
        
        if isinstance(result, dict) and 'status' in result:
            print(f"✅ Google Places respondió: {result['status']}")
            return True
        else:
            print(f"❌ Respuesta inesperada: {result}")
            return False
            
    except Exception as e:
        print(f"❌ Error en Google Places: {e}")
        return False

def test_agents():
    """Probar creación de agentes."""
    print("\n🤖 Probando agentes...")
    
    try:
        from agents import (
            create_greeter_agent, 
            create_router_agent,
            create_general_knowledge_agent,
            create_verification_agent
        )
        
        # Probar creación de cada agente
        agents_to_test = [
            ("Greeter", create_greeter_agent),
            ("Router", create_router_agent),
            ("General Knowledge", create_general_knowledge_agent),
            ("Verification", create_verification_agent)
        ]
        
        for name, create_func in agents_to_test:
            try:
                agent = create_func()
                print(f"✅ {name} Agent creado")
            except Exception as e:
                print(f"❌ Error creando {name} Agent: {e}")
                return False
        
        return True
        
    except Exception as e:
        print(f"❌ Error importando agentes: {e}")
        return False

def test_vector_db():
    """Probar base de datos vectorial."""
    print("\n🔍 Probando base de datos vectorial...")
    
    vector_db_path = Path("vector_db")
    
    if not vector_db_path.exists():
        print("⚠️  Base de datos vectorial no existe")
        print("   Ejecuta: python process_data.py")
        return False
    
    try:
        import chromadb
        client = chromadb.PersistentClient(path="./vector_db")
        collection = client.get_collection("tourism_data")
        
        # Probar conteo de documentos
        count = collection.count()
        print(f"✅ Base de datos vectorial: {count} documentos")
        
        if count == 0:
            print("⚠️  Base de datos vacía - ejecuta: python process_data.py")
            return False
        
        # Probar búsqueda
        results = collection.query(
            query_texts=["restaurantes"],
            n_results=1
        )
        
        if results and results['documents']:
            print("✅ Búsqueda vectorial funcional")
            return True
        else:
            print("❌ Error en búsqueda vectorial")
            return False
            
    except Exception as e:
        print(f"❌ Error accediendo a vector DB: {e}")
        return False

def test_full_flow():
    """Probar flujo completo del sistema."""
    print("\n🎬 Probando flujo completo...")
    
    try:
        from run import TourismAgentOrchestrator
        
        # Crear orquestador
        orchestrator = TourismAgentOrchestrator()
        print("✅ Orquestador creado")
        
        # Probar clasificación de intención
        test_message = "¿Dónde puedo comer sancocho?"
        category = orchestrator.agents['router'].run(test_message)
        print(f"✅ Clasificación funcionando: '{test_message}' → {category}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error en flujo completo: {e}")
        return False

def run_comprehensive_test():
    """Ejecutar suite completa de tests."""
    print("🧪 SUITE DE TESTING INTEGRAL")
    print("=" * 50)
    
    tests = [
        ("Entorno", test_environment),
        ("Importaciones", test_imports),
        ("Procesador de Datos", test_data_processor),
        ("Google Places", test_google_places),
        ("Agentes", test_agents),
        ("Base de Datos Vectorial", test_vector_db),
        ("Flujo Completo", test_full_flow)
    ]
    
    results = {}
    
    for test_name, test_func in tests:
        print(f"\n{'='*20} {test_name} {'='*20}")
        try:
            results[test_name] = test_func()
        except Exception as e:
            print(f"❌ Error ejecutando test {test_name}: {e}")
            results[test_name] = False
    
    # Resumen final
    print("\n" + "="*60)
    print("📊 RESUMEN DE TESTS")
    print("="*60)
    
    passed = 0
    total = len(tests)
    
    for test_name, passed_test in results.items():
        status = "✅ PASS" if passed_test else "❌ FAIL"
        print(f"{test_name:.<30} {status}")
        if passed_test:
            passed += 1
    
    print(f"\n🎯 Resultado: {passed}/{total} tests pasaron")
    
    if passed == total:
        print("🎉 ¡Todos los tests pasaron! El sistema está listo.")
    else:
        print("⚠️  Algunos tests fallaron. Revisa la configuración.")
        return False
    
    return True

def quick_test():
    """Test rápido de componentes críticos."""
    print("⚡ TEST RÁPIDO")
    print("="*30)
    
    # Tests mínimos
    if not test_environment():
        return False
    
    if not test_imports():
        return False
    
    print("\n✅ Tests críticos pasaron - sistema básico funcional")
    return True

def main():
    """Función principal."""
    if len(sys.argv) > 1 and sys.argv[1] == '--quick':
        success = quick_test()
    else:
        success = run_comprehensive_test()
    
    if not success:
        sys.exit(1)

if __name__ == "__main__":
    main()