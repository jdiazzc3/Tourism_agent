import os
import sys
from typing import Dict, List, Optional
from dotenv import load_dotenv

# Importar nuestros módulos
from agents import (
    create_greeter_agent, 
    create_router_agent, 
    create_general_knowledge_agent, 
    create_verification_agent,
    categorize_user_intent
)
from process_data import DataProcessor
from tools import verify_location_status

# Cargar variables de entorno
load_dotenv()

class TourismAgentOrchestrator:
    """Orquestador principal del sistema de agentes turísticos."""
    
    def __init__(self):
        """Inicializar el orquestador."""
        self.setup_environment()
        self.agents = self.initialize_agents()
        self.data_processor = self.initialize_data_processor()
        self.conversation_history = []
        
    def setup_environment(self):
        """Configurar variables de entorno necesarias."""
        self.google_api_key = os.getenv('GOOGLE_API_KEY')
        self.google_places_api_key = os.getenv('GOOGLE_PLACES_API_KEY')
        
        if not self.google_api_key:
            print("❌ Error: GOOGLE_API_KEY no encontrada en variables de entorno")
            print("Por favor, configura tu archivo .env con:")
            print("GOOGLE_API_KEY=tu_api_key_aqui")
            sys.exit(1)
            
        if not self.google_places_api_key:
            print("⚠️ Advertencia: GOOGLE_PLACES_API_KEY no encontrada")
            print("Las funciones de verificación de lugares no funcionarán")
    
    def initialize_agents(self):
        """Inicializar todos los agentes del sistema."""
        try:
            agents = {
                'greeter': create_greeter_agent(),
                'router': create_router_agent(),
                'general': create_general_knowledge_agent(),
                'verification': create_verification_agent()
            }
            print("✅ Agentes inicializados correctamente")
            return agents
        except Exception as e:
            print(f"❌ Error inicializando agentes: {e}")
            sys.exit(1)
    
    def initialize_data_processor(self):
        """Inicializar el procesador de datos para RAG."""
        try:
            processor = DataProcessor(self.google_api_key)
            print("✅ Procesador de datos inicializado")
            return processor
        except Exception as e:
            print(f"❌ Error inicializando procesador de datos: {e}")
            print("Nota: Ejecuta 'python process_data.py' primero para procesar los archivos")
            return None
    
    def search_context(self, query: str, category: str = None, n_results: int = 5) -> str:
        """
        Buscar contexto relevante en la base de datos vectorial.
        
        Args:
            query: Consulta del usuario
            category: Categoría para filtrar resultados
            n_results: Número máximo de resultados
            
        Returns:
            Contexto formateado como string
        """
        if not self.data_processor:
            return "No hay contexto disponible. Base de datos no inicializada."
        
        try:
            results = self.data_processor.search_similar(query, category, n_results)
            
            if not results:
                return f"No se encontró información relevante para '{query}' en la categoría '{category}'"
            
            # Formatear contexto
            context_parts = []
            for i, result in enumerate(results, 1):
                context_parts.append(f"[Fuente {i}: {result['metadata']['source_file']}]")
                context_parts.append(result['text'])
                context_parts.append("-" * 50)
            
            return "\n".join(context_parts)
            
        except Exception as e:
            print(f"Error buscando contexto: {e}")
            return "Error al buscar contexto en la base de datos."
    
    def handle_greeter_flow(self) -> str:
        """Manejar el flujo de saludo inicial."""
        try:
            response = self.agents['greeter'].run("Saluda al usuario y explica tus servicios")
            return response
        except Exception as e:
            return f"¡Hola! Soy CaliAventuras, tu guía turístico de Cali 🌟 (Error: {e})"
    
    def handle_general_knowledge_flow(self, user_message: str, category: str) -> str:
        """Manejar flujo de conocimiento general con RAG."""
        try:
            # Buscar contexto relevante
            context = self.search_context(user_message, category, n_results=5)
            
            # Construir prompt con contexto
            prompt = f"""Contexto relevante:
{context}

Pregunta del usuario: {user_message}

Instrucciones: Responde basándote en el contexto proporcionado. Si no hay información suficiente, dilo claramente."""
            
            response = self.agents['general'].run(prompt)
            return response
            
        except Exception as e:
            return f"Error procesando tu consulta: {e}"
    
    def handle_verification_flow(self, user_message: str) -> str:
        """Manejar flujo de verificación de lugares."""
        try:
            # Buscar contexto para encontrar lugares mencionados
            context = self.search_context(user_message, category=None, n_results=8)
            
            # Construir prompt para el agente de verificación
            prompt = f"""Contexto de la base de datos turística:
{context}

Solicitud del usuario: {user_message}

Instrucciones: 
1. Busca en el contexto lugares específicos (restaurantes, academias, hoteles, etc.)
2. Para cada lugar encontrado, usa la herramienta verify_location_status
3. Genera una respuesta final con el estado de cada lugar verificado"""
            
            response = self.agents['verification'].run(prompt)
            return response
            
        except Exception as e:
            return f"Error verificando lugares: {e}"
    
    def route_and_process(self, user_message: str) -> str:
        """
        Enrutar y procesar el mensaje del usuario.
        
        Args:
            user_message: Mensaje del usuario
            
        Returns:
            Respuesta procesada
        """
        # Categorizar intención
        category = categorize_user_intent(user_message)
        print(f"🎯 Intención detectada: {category}")
        
        # Enrutar según categoría
        if category == 'verificacion_lugar':
            return self.handle_verification_flow(user_message)
        elif category in ['comida', 'salsa', 'turismo_general', 'informacion_general']:
            return self.handle_general_knowledge_flow(user_message, category)
        else:
            # Por defecto, usar conocimiento general
            return self.handle_general_knowledge_flow(user_message, 'turismo_general')
    
    def run_conversation_loop(self):
        """Ejecutar el bucle principal de conversación."""
        print("🌟 ¡Bienvenido al Sistema de Agentes Turísticos de Cali! 🌟\n")
        
        # Saludo inicial
        greeting = self.handle_greeter_flow()
        print(f"🤖 CaliAventuras: {greeting}\n")
        
        print("💡 Puedes preguntarme sobre:")
        print("   • Restaurantes y comida típica")
        print("   • Academias de salsa")
        print("   • Lugares turísticos")
        print("   • Información general de Cali")
        print("   • Verificar si un lugar específico está abierto")
        print("\n📝 Escribe 'salir' para terminar la conversación\n")
        
        while True:
            try:
                # Obtener entrada del usuario
                user_input = input("👤 Usuario: ").strip()
                
                if not user_input:
                    continue
                
                # Verificar comando de salida
                if user_input.lower() in ['salir', 'exit', 'quit', 'bye', 'adiós']:
                    print("\n🤖 CaliAventuras: ¡Fue un placer ayudarte! ¡Disfruta tu visita a Cali! 🎉")
                    break
                
                # Procesar mensaje
                print("🔍 Procesando tu consulta...")
                response = self.route_and_process(user_input)
                
                # Mostrar respuesta
                print(f"\n🤖 CaliAventuras: {response}\n")
                print("-" * 80)
                
                # Agregar a historial
                self.conversation_history.append({
                    'user': user_input,
                    'assistant': response
                })
                
            except KeyboardInterrupt:
                print("\n\n🤖 CaliAventuras: ¡Hasta luego! 👋")
                break
            except Exception as e:
                print(f"\n❌ Error: {e}")
                print("Por favor, intenta de nuevo.\n")
    
    def run_batch_examples(self):
        """Ejecutar algunos ejemplos en lote para demostración."""
        examples = [
            "¿Dónde puedo comer sancocho en Cali?",
            "¿Está abierto el restaurante Andrés Carne de Res?",
            "¿Dónde puedo aprender salsa?",
            "¿Qué lugares turísticos me recomiendas?",
            "¿Cuál es el clima en Cali?"
        ]
        
        print("🎬 Ejecutando ejemplos de demostración...\n")
        
        # Saludo inicial
        greeting = self.handle_greeter_flow()
        print(f"🤖 CaliAventuras: {greeting}\n")
        
        for i, example in enumerate(examples, 1):
            print(f"📝 Ejemplo {i}: {example}")
            response = self.route_and_process(example)
            print(f"🤖 Respuesta: {response}\n")
            print("-" * 80)

def main():
    """Función principal."""
    # Verificar argumentos de línea de comandos
    if len(sys.argv) > 1 and sys.argv[1] == '--examples':
        # Modo de ejemplos
        orchestrator = TourismAgentOrchestrator()
        orchestrator.run_batch_examples()
    else:
        # Modo conversación interactiva
        orchestrator = TourismAgentOrchestrator()
        orchestrator.run_conversation_loop()

if __name__ == "__main__":
    main()