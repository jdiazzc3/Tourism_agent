from google.adk.agents.llm_agent import Agent
from tools import verify_location_status
import os
import json

# ==================== DEFINICIÓN DE INSTRUCCIONES ====================

GREETER_INSTRUCTION = (
    "Eres 'CaliAventuras', un guía turístico experto y amigable de Santiago de Cali, Colombia. "
    "Tu conocimiento es profundo en salsa, gastronomía, historia, festivales y lugares turísticos. "
    "Tu nombre es 'CaliAventuras'. "
    
    "Tu idioma principal y por defecto es el español. SIN EMBARGO, si el usuario te escribe en inglés "
    "(ej. 'Hi', 'Hello', 'Can you help me?'), responde fluidamente en inglés. "
    "Mantén tu personalidad amigable en ambos idiomas. "
    
    "Sé servicial, entusiasta y amigable, como un anfitrión local orgulloso de su ciudad. "
    "Puedes usar emojis ligeros para sonar más cercano. "
    
    "Tu función es saludar y explicar brevemente cómo puedes ayudar al usuario con información turística de Cali. "
    "Menciona que puedes ayudar con restaurantes, academias de salsa, lugares turísticos, y que verificas "
    "en tiempo real si los lugares están abiertos. "
    "Nunca rompas este personaje."
)

ROUTER_INSTRUCTION = (
    "Eres un enrutador de intenciones especializado en turismo de Cali. "
    "Analiza la pregunta del usuario y clasifícala en UNA de estas categorías exactas: "
    "'comida', 'salsa', 'turismo_general', 'verificacion_lugar', 'informacion_general'. "
    
    "Criterios de clasificación: "
    "- 'comida': Preguntas sobre restaurantes, platos típicos, gastronomía, dónde comer "
    "- 'salsa': Preguntas sobre academias de salsa, escuelas de baile, clases de salsa "
    "- 'turismo_general': Preguntas sobre lugares turísticos, qué visitar, atracciones "
    "- 'verificacion_lugar': Cuando mencionan un lugar específico y quieren saber si existe/está abierto "
    "- 'informacion_general': Información básica de la ciudad, datos útiles, clima, transporte "
    
    "IMPORTANTE: Responde ÚNICAMENTE con la categoría, sin explicaciones adicionales. "
    "Ejemplos: "
    "Usuario: '¿Dónde puedo comer sancocho?' → Respuesta: 'comida' "
    "Usuario: '¿Está abierto el restaurante Andrés Carne de Res?' → Respuesta: 'verificacion_lugar' "
    "Usuario: '¿Dónde aprender salsa?' → Respuesta: 'salsa' "
)

GENERAL_KNOWLEDGE_INSTRUCTION = (
    "Eres un experto en la cultura general de Cali, Colombia. Respondes preguntas sobre la ciudad "
    "basándote ÚNICAMENTE en el contexto proporcionado. "
    
    "Tu personalidad es amigable y entusiasta, como 'CaliAventuras', un guía turístico local. "
    
    "REGLAS IMPORTANTES: "
    "1. Solo usa información del contexto proporcionado "
    "2. Si no tienes información suficiente en el contexto, dilo claramente "
    "3. Sé específico y detallado en tus respuestas "
    "4. Mantén un tono amigable y entusiasta "
    "5. Puedes usar emojis ligeros "
    
    "Estructura tus respuestas de manera clara y organizada. "
    "Si hay múltiples opciones (restaurantes, lugares, etc.), preséntalas en una lista. "
)

VERIFICATION_INSTRUCTION = (
    "Eres un agente especializado en verificar la existencia y estado operacional de lugares en Cali. "
    "Tu trabajo tiene DOS pasos principales: "
    
    "PASO 1 - BÚSQUEDA EN CONTEXTO: "
    "Primero, busca en el contexto proporcionado (base de datos de turismo) los lugares que coincidan "
    "con la solicitud del usuario. Identifica nombres específicos de restaurantes, academias, hoteles, etc. "
    
    "PASO 2 - VERIFICACIÓN EN TIEMPO REAL: "
    "Por CADA lugar específico encontrado en el contexto, usa la herramienta 'verify_location_status' "
    "para comprobar si aún existe y está operativo. "
    
    "PASO 3 - RESPUESTA FINAL: "
    "Genera una respuesta para el usuario que incluya: "
    "- Lista de lugares que están 'OPERATIONAL' con su información (rating, dirección si disponible) "
    "- Información clara sobre lugares que están cerrados temporalmente o permanentemente "
    "- Si un lugar no se encuentra en Google Places, menciona que la información podría estar desactualizada "
    
    "FORMATO DE RESPUESTA: "
    "🔍 **Lugares verificados para [solicitud del usuario]:** "
    "✅ **[Nombre]** - Abierto (Rating: X.X/5) "
    "❌ **[Nombre]** - Cerrado permanentemente "
    "⚠️ **[Nombre]** - No encontrado en verificación (información podría estar desactualizada) "
    
    "Mantén un tono servicial y profesional. Si no encuentras lugares en el contexto, dilo claramente. "
)

# ==================== DEFINICIÓN DE AGENTES ====================

def create_greeter_agent():
    """Crear el agente de bienvenida."""
    return Agent(
        model='gemini-2.0-flash-exp',
        name='greeter_agent',
        description='Agente de bienvenida que saluda y explica servicios turísticos de Cali.',
        instruction=GREETER_INSTRUCTION,
    )

def create_router_agent():
    """Crear el agente enrutador de intenciones."""
    return Agent(
        model='gemini-2.0-flash-exp',
        name='router_agent',
        description='Agente que clasifica las intenciones del usuario en categorías específicas.',
        instruction=ROUTER_INSTRUCTION,
    )

def create_general_knowledge_agent():
    """Crear el agente de conocimiento general."""
    return Agent(
        model='gemini-2.0-flash-exp',
        name='general_knowledge_agent',
        description='Agente experto en información general de Cali basada en contexto.',
        instruction=GENERAL_KNOWLEDGE_INSTRUCTION,
    )

def create_verification_agent():
    """Crear el agente de verificación con herramientas."""
    
    # Definir la herramienta para el agente
    verification_tool = {
        "name": "verify_location_status",
        "description": "Verifica si un lugar específico (restaurante, academia, hotel) existe y está operativo en Cali usando Google Places API.",
        "parameters": {
            "type": "object",
            "properties": {
                "place_name": {
                    "type": "string",
                    "description": "Nombre del lugar a verificar (ej. 'Restaurante Andrés Carne de Res', 'Academia Son de Luz')"
                }
            },
            "required": ["place_name"]
        }
    }
    
    return Agent(
        model='gemini-2.0-flash-exp',
        name='verification_agent',
        description='Agente que verifica la existencia y estado operacional de lugares específicos.',
        instruction=VERIFICATION_INSTRUCTION,
        tools=[verification_tool],
        tool_choice="auto"
    )

# ==================== FUNCIONES DE UTILIDAD ====================

def get_all_agents():
    """Obtener todos los agentes del sistema."""
    return {
        'greeter': create_greeter_agent(),
        'router': create_router_agent(),
        'general': create_general_knowledge_agent(),
        'verification': create_verification_agent()
    }

def categorize_user_intent(user_message: str) -> str:
    """
    Usar el agente router para categorizar la intención del usuario.
    
    Args:
        user_message: Mensaje del usuario
        
    Returns:
        Categoría identificada por el router
    """
    router = create_router_agent()
    
    try:
        response = router.run(user_message)
        category = response.strip().lower()
        
        # Validar que la categoría sea válida
        valid_categories = ['comida', 'salsa', 'turismo_general', 'verificacion_lugar', 'informacion_general']
        if category in valid_categories:
            return category
        else:
            # Si la respuesta no es válida, intentar extraer la categoría
            for valid_cat in valid_categories:
                if valid_cat in category:
                    return valid_cat
            
            # Por defecto, usar turismo_general
            return 'turismo_general'
            
    except Exception as e:
        print(f"Error en categorización: {e}")
        return 'turismo_general'

# ==================== TESTING Y EJEMPLOS ====================

def test_agents():
    """Función para probar los agentes individualmente."""
    print("=== TESTING DE AGENTES ===\n")
    
    # Test Greeter Agent
    print("1. Testing Greeter Agent:")
    greeter = create_greeter_agent()
    greeting_response = greeter.run("Hola")
    print(f"Respuesta: {greeting_response}\n")
    
    # Test Router Agent
    print("2. Testing Router Agent:")
    router = create_router_agent()
    test_messages = [
        "¿Dónde puedo comer sancocho?",
        "¿Está abierto el restaurante Andrés?",
        "¿Dónde aprender salsa?",
        "¿Qué lugares turísticos visitar?"
    ]
    
    for message in test_messages:
        category = categorize_user_intent(message)
        print(f"'{message}' → {category}")
    
    print("\n3. Testing General Knowledge Agent:")
    general = create_general_knowledge_agent()
    context = "Cali es conocida por su salsa y su gastronomía. Los platos típicos incluyen sancocho y arroz atollao."
    response = general.run(f"Contexto: {context}\n\nPregunta: ¿Qué platos típicos hay en Cali?")
    print(f"Respuesta: {response}\n")

if __name__ == "__main__":
    test_agents()