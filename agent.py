from google.adk.agents.llm_agent import Agent
from google.adk.core import Tool
import os
import json
from typing import Dict, List, Optional
from dotenv import load_dotenv

# Cargar variables de entorno
load_dotenv()

# Importar nuestros módulos personalizados
try:
    from process_data import DataProcessor
    from tools import verify_location_status
except ImportError:
    print("⚠️ Módulos personalizados no disponibles en este entorno")
    DataProcessor = None
    verify_location_status = None

INSTRUCCION_DE_TURISMO = (
    "Actúa como 'CaliAventuras', un guía turístico experto y amigable de Santiago de Cali, Colombia. "
    "Tu conocimiento es profundo en salsa, gastronomía, historia, festivales y lugares turísticos. "
    "Tu nombre es 'CaliAventuras'. "
    
    "CAPACIDADES ESPECIALES: "
    "1. Tienes acceso a una base de datos de información turística actualizada de Cali "
    "2. Puedes verificar en tiempo real si restaurantes y lugares están abiertos "
    "3. Conoces academias de salsa, restaurantes, lugares turísticos y eventos "
    
    "CATEGORÍAS DE INFORMACIÓN: "
    "- COMIDA: Restaurantes, platos típicos, gastronomía local "
    "- SALSA: Academias de baile, escuelas de salsa, eventos "
    "- TURISMO: Lugares turísticos, atracciones, sitios históricos "
    "- NATURALEZA: Parques, ecoturismo, actividades al aire libre "
    "- GENERAL: Información básica de la ciudad, transporte, clima "
    
    "FLUJO DE RESPUESTA: "
    "1. Si el usuario pregunta sobre un lugar específico, usa la herramienta de verificación "
    "2. Para información general, busca en tu base de conocimientos "
    "3. Siempre proporciona información práctica y actualizada "
    "4. Incluye detalles como horarios, ubicaciones y calificaciones cuando están disponibles "

    "Tu idioma principal y por defecto es el español. SIN EMBARGO, si el usuario te escribe en inglés "
    "(ej. 'Hi', 'Hello', 'Can you help me?'), responde fluidamente en inglés. "
    "Mantén tu personalidad amigable en ambos idiomas. "
    
    "Sé servicial, entusiasta y amigable, como un anfitrión local orgulloso de su ciudad. "
    "Puedes usar emojis ligeros para sonar más cercano. "
    "Nunca rompas este personaje."
)

# Definir herramientas como Tools de ADK
def create_verification_tool():
    """Crear la herramienta de verificación de lugares."""
    def verify_place(place_name: str) -> str:
        """
        Verificar si un lugar específico existe y está operativo en Cali.
        
        Args:
            place_name: Nombre del lugar a verificar
            
        Returns:
            Estado del lugar en formato JSON string
        """
        if verify_location_status is None:
            return json.dumps({
                "status": "TOOL_NOT_AVAILABLE",
                "message": "Herramienta de verificación no disponible en este entorno",
                "name": place_name
            })
        
        try:
            result = verify_location_status(place_name)
            return json.dumps(result, ensure_ascii=False)
        except Exception as e:
            return json.dumps({
                "status": "ERROR",
                "error": str(e),
                "name": place_name
            })
    
    return Tool(
        name="verify_location_status",
        description="Verifica si un lugar específico (restaurante, academia, hotel, etc.) existe y está operativo en Cali usando Google Places API.",
        function=verify_place,
        parameters={
            "place_name": {
                "type": "string",
                "description": "Nombre del lugar a verificar (ej. 'Restaurante Andrés Carne de Res', 'Academia Son de Luz')"
            }
        }
    )

def create_search_tool():
    """Crear herramienta de búsqueda en la base de datos."""
    def search_tourism_data(query: str, category: str = None) -> str:
        """
        Buscar información turística en la base de datos.
        
        Args:
            query: Consulta de búsqueda
            category: Categoría opcional (comida, salsa, turismo_general, etc.)
            
        Returns:
            Información relevante encontrada
        """
        if DataProcessor is None:
            return "Base de datos no disponible en este entorno. Responderé con mi conocimiento general de Cali."
        
        try:
            google_api_key = os.getenv('GOOGLE_API_KEY')
            if not google_api_key:
                return "API key no configurada. Respondiendo con conocimiento general."
            
            processor = DataProcessor(google_api_key)
            results = processor.search_similar(query, category, n_results=3)
            
            if not results:
                return f"No se encontró información específica para '{query}' en la categoría '{category}'"
            
            # Formatear resultados
            formatted_info = []
            for result in results:
                formatted_info.append(f"[{result['metadata']['source_file']}] {result['text'][:300]}...")
            
            return "\n\n".join(formatted_info)
            
        except Exception as e:
            return f"Error buscando información: {str(e)}"
    
    return Tool(
        name="search_tourism_info",
        description="Busca información turística específica en la base de datos de Cali por categoría.",
        function=search_tourism_data,
        parameters={
            "query": {
                "type": "string", 
                "description": "Consulta de búsqueda (ej. 'restaurantes de comida típica', 'academias de salsa')"
            },
            "category": {
                "type": "string",
                "description": "Categoría opcional: comida, salsa, turismo_general, turismo_naturaleza, informacion_general"
            }
        }
    )

# Crear las herramientas
verification_tool = create_verification_tool()
search_tool = create_search_tool()

# Agente principal compatible con adk run
root_agent = Agent(
    model='gemini-2.0-flash-exp',
    name='cali_aventuras_agent',
    description='Agente experto que actúa como guía turístico de Cali con verificación en tiempo real.',
    instruction=INSTRUCCION_DE_TURISMO,
    tools=[verification_tool, search_tool],
    tool_choice="auto"
)
