# ============================================================================
# Ecuador Data Guard - ChromaDB Configuration
# ============================================================================

import os
from typing import Optional, List
import chromadb
from chromadb.config import Settings
from chromadb.utils import embedding_functions
from pathlib import Path


class ChromaConfig:
    """Configuración de ChromaDB para el proyecto"""
    
    # Colecciones
    COLLECTION_LOPDP = "lopdp_normativa"
    COLLECTION_GUIAS_SPDP = "guias_tecnicas_spdp"
    COLLECTION_ARTICULOS = "articulos_normativos"
    COLLECTION_RESOLUCIONES = "resoluciones_spdp"
    
    def __init__(self, persist_directory: Optional[str] = None):
        """
        Inicializa configuración de ChromaDB
        
        Args:
            persist_directory: Directorio de persistencia. 
                           Default: de variable CHROMA_PERSIST_DIR o "./data/chroma_db"
        """
        self.persist_directory = persist_directory or os.getenv(
            "CHROMA_PERSIST_DIR",
            "./backend/data/chroma_db"
        )
        
        self.host = os.getenv("CHROMA_HOST", "localhost")
        self.port = os.getenv("CHROMA_PORT", "8001")
        
        # Crear directorio si no existe
        Path(self.persist_directory).mkdir(parents=True, exist_ok=True)
        
        # Inicializar cliente
        self.client = self._initialize_client()
        
        # Embedding function (Ollama embeddings)
        self.embedding_function = embedding_functions.OllamaEmbeddingFunction(
            model_name="nomic-embed-text"
        )
    
    def _initialize_client(self) -> chromadb.Client:
        """
        Inicializa cliente ChromaDB con persistencia
        
        Returns:
            Client de ChromaDB
        """
        # Cliente persistente (modo local)
        client = chromadb.PersistentClient(
            path=self.persist_directory,
            settings=Settings(
                anonymized_telemetry=False,
                allow_reset=True
            )
        )
        
        return client
    
    def get_or_create_collection(self, name: str, 
                               metadata: Optional[dict] = None) -> chromadb.Collection:
        """
        Obtiene o crea una colección en ChromaDB
        
        Args:
            name: Nombre de la colección (ej. 'lopdp_normativa', 'guias_tecnicas')
            metadata: Metadatos de la colección
            
        Returns:
            Colección de ChromaDB
        """
        try:
            collection = self.client.get_collection(name=name)
            print(f"✅ Colección existente: {name}")
            return collection
        except Exception:
            print(f"📝 Creando nueva colección: {name}")
            collection = self.client.create_collection(
                name=name,
                metadata=metadata or {},
                embedding_function=self.embedding_function
            )
            return collection
    
    def get_collection(self, name: str) -> Optional[chromadb.Collection]:
        """
        Obtiene una colección existente
        
        Args:
            name: Nombre de la colección
            
        Returns:
            Colección de ChromaDB o None si no existe
        """
        try:
            return self.client.get_collection(name=name)
        except Exception:
            return None
    
    def list_collections(self) -> List[str]:
        """
        Lista todas las colecciones
        
        Returns:
            Lista de nombres de colecciones
        """
        collections = self.client.list_collections()
        return [c.name for c in collections]
    
    def reset_database(self) -> None:
        """Resetea la base de datos (⚠️ usar con cuidado)"""
        self.client.reset()
        print("⚠️ Base de datos ChromaDB reseteada")
    
    def delete_collection(self, name: str) -> bool:
        """
        Elimina una colección específica
        
        Args:
            name: Nombre de la colección a eliminar
            
        Returns:
            True si se eliminó exitosamente
        """
        try:
            self.client.delete_collection(name=name)
            print(f"🗑️ Colección eliminada: {name}")
            return True
        except Exception as e:
            print(f"❌ Error eliminando colección {name}: {e}")
            return False
    
    def count_documents(self, collection_name: str) -> int:
        """
        Cuenta documentos en una colección
        
        Args:
            collection_name: Nombre de la colección
            
        Returns:
            Número de documentos en la colección
        """
        collection = self.get_collection(collection_name)
        if collection:
            return collection.count()
        return 0


# Instancia global de configuración ChromaDB
chroma_config = ChromaConfig()
