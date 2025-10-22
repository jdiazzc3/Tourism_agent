import os
import re
import json
from typing import Dict, List, Tuple
import PyPDF2
import google.generativeai as genai
import chromadb
from chromadb.config import Settings
from dotenv import load_dotenv

# Cargar variables de entorno
load_dotenv()

class DataProcessor:
    def __init__(self, google_api_key: str):
        """Inicializar el procesador de datos con la API key de Google."""
        genai.configure(api_key=google_api_key)
        self.embedding_model = "models/text-embedding-004"
        
        # Inicializar ChromaDB
        self.chroma_client = chromadb.PersistentClient(path="./vector_db")
        try:
            self.collection = self.chroma_client.get_collection("tourism_data")
        except:
            self.collection = self.chroma_client.create_collection("tourism_data")
    
    def categorize_by_filename(self, filename: str) -> str:
        """Asignar categoría basada en el nombre del archivo."""
        filename_lower = filename.lower()
        
        if "platos" in filename_lower or "tipicos" in filename_lower:
            return "comida"
        elif "imperdibles" in filename_lower:
            return "turismo_general"
        elif "directorio" in filename_lower:
            return "salsa"  # Asumiendo que el directorio contiene academias de salsa
        elif "naturaleza" in filename_lower:
            return "turismo_naturaleza"
        elif "general_info" in filename_lower:
            return "informacion_general"
        else:
            return "general"
    
    def extract_text_from_pdf(self, pdf_path: str) -> str:
        """Extraer texto de un archivo PDF."""
        try:
            with open(pdf_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                text = ""
                for page in pdf_reader.pages:
                    text += page.extract_text() + "\n"
                return text
        except Exception as e:
            print(f"Error extrayendo texto de {pdf_path}: {e}")
            return ""
    
    def extract_text_from_txt(self, txt_path: str) -> str:
        """Extraer texto de un archivo TXT."""
        try:
            with open(txt_path, 'r', encoding='utf-8') as file:
                return file.read()
        except Exception as e:
            print(f"Error extrayendo texto de {txt_path}: {e}")
            return ""
    
    def chunk_text(self, text: str, chunk_size: int = 1000, overlap: int = 200) -> List[str]:
        """Dividir texto en fragmentos manejables con superposición."""
        if len(text) <= chunk_size:
            return [text]
        
        chunks = []
        start = 0
        
        while start < len(text):
            end = start + chunk_size
            if end > len(text):
                end = len(text)
            
            chunk = text[start:end]
            
            # Intentar cortar en una oración completa
            if end < len(text):
                last_period = chunk.rfind('.')
                last_exclamation = chunk.rfind('!')
                last_question = chunk.rfind('?')
                last_sentence_end = max(last_period, last_exclamation, last_question)
                
                if last_sentence_end > chunk_size // 2:
                    chunk = chunk[:last_sentence_end + 1]
                    end = start + len(chunk)
            
            chunks.append(chunk.strip())
            start = end - overlap
            
            if start >= len(text):
                break
        
        return chunks
    
    def generate_embedding(self, text: str) -> List[float]:
        """Generar embedding para un texto usando el modelo de Google."""
        try:
            result = genai.embed_content(
                model=self.embedding_model,
                content=text,
                task_type="retrieval_document"
            )
            return result['embedding']
        except Exception as e:
            print(f"Error generando embedding: {e}")
            return []
    
    def process_file(self, file_path: str) -> List[Dict]:
        """Procesar un archivo individual y retornar fragmentos con metadatos."""
        filename = os.path.basename(file_path)
        category = self.categorize_by_filename(filename)
        
        print(f"Procesando {filename} (categoría: {category})")
        
        # Extraer texto según el tipo de archivo
        if file_path.endswith('.pdf'):
            text = self.extract_text_from_pdf(file_path)
        elif file_path.endswith('.txt'):
            text = self.extract_text_from_txt(file_path)
        else:
            print(f"Tipo de archivo no soportado: {filename}")
            return []
        
        if not text.strip():
            print(f"No se pudo extraer texto de {filename}")
            return []
        
        # Dividir en fragmentos
        chunks = self.chunk_text(text)
        
        # Procesar cada fragmento
        processed_chunks = []
        for i, chunk in enumerate(chunks):
            if len(chunk.strip()) < 50:  # Ignorar fragmentos muy pequeños
                continue
                
            embedding = self.generate_embedding(chunk)
            if not embedding:
                continue
            
            chunk_data = {
                'id': f"{filename}_{i}",
                'text': chunk,
                'category': category,
                'source_file': filename,
                'chunk_index': i,
                'embedding': embedding
            }
            processed_chunks.append(chunk_data)
        
        return processed_chunks
    
    def store_in_vector_db(self, chunks_data: List[Dict]):
        """Almacenar fragmentos en la base de datos vectorial."""
        documents = []
        embeddings = []
        metadatas = []
        ids = []
        
        for chunk in chunks_data:
            documents.append(chunk['text'])
            embeddings.append(chunk['embedding'])
            metadatas.append({
                'category': chunk['category'],
                'source_file': chunk['source_file'],
                'chunk_index': chunk['chunk_index']
            })
            ids.append(chunk['id'])
        
        if documents:
            self.collection.add(
                documents=documents,
                embeddings=embeddings,
                metadatas=metadatas,
                ids=ids
            )
            print(f"Almacenados {len(documents)} fragmentos en la base de datos vectorial")
    
    def process_all_files(self, data_directory: str = "."):
        """Procesar todos los archivos PDF y TXT en el directorio."""
        print("Iniciando procesamiento de archivos...")
        
        # Buscar archivos PDF y TXT
        files_to_process = []
        for filename in os.listdir(data_directory):
            if filename.endswith(('.pdf', '.txt')):
                files_to_process.append(os.path.join(data_directory, filename))
        
        if not files_to_process:
            print("No se encontraron archivos PDF o TXT para procesar")
            return
        
        all_chunks = []
        
        # Procesar cada archivo
        for file_path in files_to_process:
            chunks = self.process_file(file_path)
            all_chunks.extend(chunks)
        
        # Almacenar en la base de datos vectorial
        if all_chunks:
            self.store_in_vector_db(all_chunks)
            print(f"Procesamiento completado. Total de fragmentos: {len(all_chunks)}")
        else:
            print("No se generaron fragmentos para almacenar")
    
    def search_similar(self, query: str, category: str = None, n_results: int = 5) -> List[Dict]:
        """Buscar fragmentos similares a una consulta."""
        query_embedding = self.generate_embedding(query)
        if not query_embedding:
            return []
        
        # Crear filtros si se especifica categoría
        where_filter = {"category": category} if category else None
        
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=n_results,
            where=where_filter
        )
        
        # Formatear resultados
        formatted_results = []
        if results['documents']:
            for i, doc in enumerate(results['documents'][0]):
                result = {
                    'text': doc,
                    'metadata': results['metadatas'][0][i],
                    'distance': results['distances'][0][i] if 'distances' in results else None
                }
                formatted_results.append(result)
        
        return formatted_results

def main():
    """Función principal para ejecutar el procesamiento."""
    # Verificar que existe la API key
    google_api_key = os.getenv('GOOGLE_API_KEY')
    if not google_api_key:
        print("Error: No se encontró GOOGLE_API_KEY en las variables de entorno")
        print("Por favor, crea un archivo .env con tu API key:")
        print("GOOGLE_API_KEY=tu_api_key_aqui")
        return
    
    # Crear el procesador e iniciar
    processor = DataProcessor(google_api_key)
    processor.process_all_files()
    
    # Ejemplo de búsqueda
    print("\n--- Ejemplo de búsqueda ---")
    results = processor.search_similar("restaurantes de comida típica", category="comida", n_results=3)
    for result in results:
        print(f"Categoría: {result['metadata']['category']}")
        print(f"Archivo: {result['metadata']['source_file']}")
        print(f"Texto: {result['text'][:200]}...")
        print("-" * 50)

if __name__ == "__main__":
    main()