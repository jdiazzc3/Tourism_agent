import os
import requests
import time
from typing import Dict, Optional
from dotenv import load_dotenv

# Cargar variables de entorno
load_dotenv()

class GooglePlacesTool:
    def __init__(self, api_key: str):
        """Inicializar con la API key de Google Places."""
        self.api_key = api_key
        self.base_url = "https://maps.googleapis.com/maps/api/place"
        
    def verify_location_status(self, place_name: str, location: str = "Cali, Colombia") -> Dict:
        """
        Verificar el estado de un lugar usando Google Places API.
        
        Args:
            place_name: Nombre del lugar a verificar
            location: Ubicación para acotar la búsqueda (por defecto Cali, Colombia)
            
        Returns:
            Diccionario con el estado del lugar
        """
        try:
            # Paso 1: Buscar el lugar usando Find Place
            search_query = f"{place_name} {location}"
            find_place_url = f"{self.base_url}/findplacefromtext/json"
            
            find_place_params = {
                'input': search_query,
                'inputtype': 'textquery',
                'fields': 'place_id,name,rating,business_status,geometry',
                'key': self.api_key
            }
            
            print(f"Buscando: {search_query}")
            response = requests.get(find_place_url, params=find_place_params)
            
            if response.status_code != 200:
                return {
                    "status": "API_ERROR",
                    "error": f"Error en la API: {response.status_code}",
                    "name": place_name
                }
            
            data = response.json()
            
            if data['status'] != 'OK':
                if data['status'] == 'ZERO_RESULTS':
                    return {
                        "status": "NOT_FOUND",
                        "name": place_name,
                        "message": f"No se encontró '{place_name}' en {location}"
                    }
                else:
                    return {
                        "status": "API_ERROR",
                        "error": f"Error de API: {data['status']}",
                        "name": place_name
                    }
            
            if not data.get('candidates'):
                return {
                    "status": "NOT_FOUND",
                    "name": place_name,
                    "message": f"No se encontraron candidatos para '{place_name}'"
                }
            
            # Tomar el primer candidato (más relevante)
            place = data['candidates'][0]
            place_id = place.get('place_id')
            
            if not place_id:
                return {
                    "status": "NOT_FOUND",
                    "name": place_name,
                    "message": "No se pudo obtener ID del lugar"
                }
            
            # Paso 2: Obtener detalles del lugar
            details_url = f"{self.base_url}/details/json"
            details_params = {
                'place_id': place_id,
                'fields': 'name,rating,business_status,formatted_address,opening_hours,price_level,types,website,formatted_phone_number,user_ratings_total',
                'key': self.api_key
            }
            
            time.sleep(0.1)  # Pequeña pausa para evitar rate limiting
            details_response = requests.get(details_url, params=details_params)
            
            if details_response.status_code != 200:
                # Si no podemos obtener detalles, usar la info básica
                return self._format_basic_result(place, place_name)
            
            details_data = details_response.json()
            
            if details_data['status'] != 'OK':
                return self._format_basic_result(place, place_name)
            
            # Formatear resultado completo
            place_details = details_data['result']
            return self._format_detailed_result(place_details, place_name)
            
        except requests.RequestException as e:
            return {
                "status": "NETWORK_ERROR",
                "error": f"Error de red: {str(e)}",
                "name": place_name
            }
        except Exception as e:
            return {
                "status": "ERROR",
                "error": f"Error inesperado: {str(e)}",
                "name": place_name
            }
    
    def _format_basic_result(self, place: Dict, original_name: str) -> Dict:
        """Formatear resultado básico cuando no se pueden obtener detalles."""
        business_status = place.get('business_status', 'UNKNOWN')
        
        # Mapear estados de Google Places a nuestros estados
        if business_status == 'OPERATIONAL':
            status = "OPERATIONAL"
        elif business_status == 'CLOSED_TEMPORARILY':
            status = "CLOSED_TEMPORARILY"
        elif business_status == 'CLOSED_PERMANENTLY':
            status = "CLOSED_PERMANENTLY"
        else:
            status = "OPERATIONAL"  # Asumir operativo si no se especifica
        
        result = {
            "status": status,
            "name": place.get('name', original_name),
            "original_query": original_name
        }
        
        if 'rating' in place:
            result['rating'] = place['rating']
        
        return result
    
    def _format_detailed_result(self, place_details: Dict, original_name: str) -> Dict:
        """Formatear resultado detallado."""
        business_status = place_details.get('business_status', 'OPERATIONAL')
        
        # Mapear estados
        if business_status == 'OPERATIONAL':
            status = "OPERATIONAL"
        elif business_status == 'CLOSED_TEMPORARILY':
            status = "CLOSED_TEMPORARILY"
        elif business_status == 'CLOSED_PERMANENTLY':
            status = "CLOSED_PERMANENTLY"
        else:
            status = "OPERATIONAL"
        
        result = {
            "status": status,
            "name": place_details.get('name', original_name),
            "original_query": original_name,
            "address": place_details.get('formatted_address', ''),
            "types": place_details.get('types', [])
        }
        
        # Agregar información adicional si está disponible
        if 'rating' in place_details:
            result['rating'] = place_details['rating']
        
        if 'user_ratings_total' in place_details:
            result['total_ratings'] = place_details['user_ratings_total']
        
        if 'price_level' in place_details:
            result['price_level'] = place_details['price_level']
        
        if 'formatted_phone_number' in place_details:
            result['phone'] = place_details['formatted_phone_number']
        
        if 'website' in place_details:
            result['website'] = place_details['website']
        
        # Información de horarios
        if 'opening_hours' in place_details:
            opening_hours = place_details['opening_hours']
            result['is_open_now'] = opening_hours.get('open_now', None)
            if 'weekday_text' in opening_hours:
                result['hours'] = opening_hours['weekday_text']
        
        return result
    
    def search_places_by_type(self, place_type: str, location: str = "Cali, Colombia", radius: int = 5000) -> List[Dict]:
        """
        Buscar lugares por tipo en una ubicación específica.
        
        Args:
            place_type: Tipo de lugar (restaurant, school, etc.)
            location: Ubicación central de búsqueda
            radius: Radio de búsqueda en metros
        """
        try:
            # Primero, geocodificar la ubicación
            geocode_url = "https://maps.googleapis.com/maps/api/geocode/json"
            geocode_params = {
                'address': location,
                'key': self.api_key
            }
            
            geocode_response = requests.get(geocode_url, params=geocode_params)
            geocode_data = geocode_response.json()
            
            if geocode_data['status'] != 'OK' or not geocode_data['results']:
                return []
            
            # Obtener coordenadas
            location_coords = geocode_data['results'][0]['geometry']['location']
            lat, lng = location_coords['lat'], location_coords['lng']
            
            # Buscar lugares cercanos
            nearby_url = f"{self.base_url}/nearbysearch/json"
            nearby_params = {
                'location': f"{lat},{lng}",
                'radius': radius,
                'type': place_type,
                'key': self.api_key
            }
            
            response = requests.get(nearby_url, params=nearby_params)
            data = response.json()
            
            if data['status'] != 'OK':
                return []
            
            results = []
            for place in data.get('results', [])[:10]:  # Limitar a 10 resultados
                result = self._format_basic_result(place, place.get('name', ''))
                results.append(result)
            
            return results
            
        except Exception as e:
            print(f"Error buscando lugares por tipo: {e}")
            return []

# Función principal para usar en los agentes
def verify_location_status(place_name: str) -> Dict:
    """
    Función wrapper para verificar el estado de un lugar.
    Esta es la función que utilizarán los agentes.
    """
    google_api_key = os.getenv('GOOGLE_PLACES_API_KEY')
    if not google_api_key:
        return {
            "status": "CONFIG_ERROR",
            "error": "No se encontró GOOGLE_PLACES_API_KEY en las variables de entorno",
            "name": place_name
        }
    
    places_tool = GooglePlacesTool(google_api_key)
    return places_tool.verify_location_status(place_name)

# Ejemplo de uso y testing
def test_places_tool():
    """Función para probar la herramienta de Places."""
    google_api_key = os.getenv('GOOGLE_PLACES_API_KEY')
    if not google_api_key:
        print("Error: Configura GOOGLE_PLACES_API_KEY en el archivo .env")
        return
    
    tool = GooglePlacesTool(google_api_key)
    
    # Casos de prueba
    test_cases = [
        "Restaurante Platillos Voladores",
        "Andrés Carne de Res",
        "Academia de Salsa Son de Luz",
        "Lugar Inexistente XYZ123"
    ]
    
    for place in test_cases:
        print(f"\nProbando: {place}")
        result = tool.verify_location_status(place)
        print(f"Resultado: {result}")

if __name__ == "__main__":
    test_places_tool()