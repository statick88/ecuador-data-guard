# ============================================================================
# Ecuador Data Guard - Vector Store (ChromaDB)
# ============================================================================

import os
from typing import List, Dict, Optional, Any
from datetime import datetime
from pathlib import Path
import chromadb
from chromadb.config import Settings
from chromadb.utils import embedding_functions


class VectorStore:
    """
    Gestor de la base de datos vectorial (ChromaDB).
    
    Responsibilities:
    - Crear y gestionar colecciones
    - Indexar documentos
    - Buscar similitud
    - Eliminar y actualizar documentos
    
    Usage:
        store = VectorStore()
        
        # Indexar documentos
        store.add_documents(
            collection_name="lopdp",
            documents=[doc1, doc2, doc3],
            metadatas=[{...}, {...}, {...}],
            ids=["id1", "id2", "id3"]
        )
        
        # Buscar similitud
        results = store.search("articulo 9 consentimiento", collection_name="lopdp")
    
    Attributes:
        client: Cliente de ChromaDB
        embedding_function: Función de embedding
        collections: Caché de colecciones
    """
    
    # Colecciones por defecto
    COLLECTION_LOPDP = "lopdp_normativa"
    COLLECTION_RESOLUCIONES = "resoluciones_spdp"
    COLLECTION_GUIAS = "guias_tecnicas"
    COLLECTION_JURISPRUDENCIA = "jurisprudencia"
    
    def __init__(self, persist_directory: Optional[str] = None):
        """
        Inicializa el VectorStore.
        
        Args:
            persist_directory: Directorio de persistencia
        """
        self.persist_directory = persist_directory or os.getenv(
            "CHROMA_PERSIST_DIR", 
            "./backend/data/chroma_db"
        )
        
        # Crear directorio si no existe
        Path(self.persist_directory).mkdir(parents=True, exist_ok=True)
        
        # Cliente persistente
        self.client = chromadb.PersistentClient(
            path=self.persist_directory,
            settings=Settings(
                anonymized_telemetry=False,
                allow_reset=True
            )
        )
        
        # Embedding function (usando sentence-transformers)
        self.embedding_function = embedding_functions.SentenceTransformerEmbeddingFunction(
            model_name="all-MiniLM-L6-v2"
        )
        
        # Caché de colecciones
        self._collections_cache: Dict[str, chromadb.Collection] = {}
    
    def _get_or_create_collection(self, 
                                  name: str,
                                  metadata: Optional[Dict] = None) -> chromadb.Collection:
        """
        Obtiene o crea una colección.
        
        Args:
            name: Nombre de la colección
            metadata: Metadatos de la colección
            
        Returns:
            Colección de ChromaDB
        """
        # Verificar caché
        if name in self._collections_cache:
            return self._collections_cache[name]
        
        try:
            collection = self.client.get_collection(name=name)
            print(f"✅ Colección existente: {name}")
        except Exception:
            print(f"📝 Creando nueva colección: {name}")
            collection = self.client.create_collection(
                name=name,
                metadata=metadata or {
                    "created_at": datetime.now().isoformat(),
                    "description": f"Colección {name}"
                },
                embedding_function=self.embedding_function
            )
        
        # Guardar en caché
        self._collections_cache[name] = collection
        return collection
    
    def add_documents(self,
                      collection_name: str,
                      documents: List[str],
                      metadatas: Optional[List[Dict]] = None,
                      ids: Optional[List[str]] = None,
                      reset_collection: bool = False) -> Dict[str, Any]:
        """
        Añade documentos a una colección.
        
        Args:
            collection_name: Nombre de la colección
            documents: Lista de documentos
            metadatas: Metadatos por documento
            ids: IDs por documento
            reset_collection: Si True, elimina la colección primero
            
        Returns:
            Dict con resultado de la operación
        """
        if reset_collection:
            self.delete_collection(collection_name)
        
        collection = self._get_or_create_collection(collection_name)
        
        # Generar IDs si no se proporcionan
        if ids is None:
            ids = [f"doc_{i}_{datetime.now().timestamp()}" for i in range(len(documents))]
        
        # Agregar documentos
        collection.add(
            documents=documents,
            metadatas=metadatas,
            ids=ids
        )
        
        return {
            "success": True,
            "documents_added": len(documents),
            "collection": collection_name,
            "count": collection.count()
        }
    
    def search(self,
               query: str,
               collection_name: str,
               n_results: int = 5,
               where: Optional[Dict] = None,
               where_document: Optional[Dict] = None) -> Dict[str, Any]:
        """
        Busca documentos similares.
        
        Args:
            query: Consulta de búsqueda
            collection_name: Nombre de la colección
            n_results: Número de resultados
            where: Filtro de metadatos
            where_document: Filtro en el documento
            
        Returns:
            Dict con resultados de búsqueda
        """
        collection = self._get_or_create_collection(collection_name)
        
        # Realizar búsqueda
        results = collection.query(
            query_texts=[query],
            n_results=n_results,
            where=where,
            where_document=where_document,
            include=["documents", "metadatas", "distances"]
        )
        
        return {
            "query": query,
            "collection": collection_name,
            "results_count": len(results.get('ids', [[]])[0]) if results.get('ids') else 0,
            "documents": results.get('documents', [[]])[0] if results.get('documents') else [],
            "metadatas": results.get('metadatas', [[]])[0] if results.get('metadatas') else [],
            "distances": results.get('distances', [[]])[0] if results.get('distances') else [],
        }
    
    def search_with_score_threshold(self,
                                   query: str,
                                   collection_name: str,
                                   score_threshold: float = 0.7,
                                   n_results: int = 10) -> List[Dict]:
        """
        Busca con filtrado por score de similitud.
        
        Args:
            query: Consulta de búsqueda
            collection_name: Nombre de la colección
            score_threshold: Umbral de similitud (0-1, mayor = más similar)
            n_results: Número de resultados a considerar
            
        Returns:
            Lista de documentos filtrados
        """
        results = self.search(
            query=query,
            collection_name=collection_name,
            n_results=n_results
        )
        
        filtered = []
        for i, (doc, metadata, distance) in enumerate(zip(
            results.get("documents", []),
            results.get("metadatas", []),
            results.get("distances", [])
        )):
            # Convertir distancia a similitud (1 - distancia)
            similarity = 1 - distance if distance <= 1 else 0
            
            if similarity >= score_threshold:
                filtered.append({
                    "document": doc,
                    "metadata": metadata,
                    "similarity": similarity,
                    "id": results.get("ids", [[]])[0][i] if results.get("ids") else None
                })
        
        return filtered
    
    def get_collection_info(self, collection_name: str) -> Dict[str, Any]:
        """
        Obtiene información de una colección.
        
        Args:
            collection_name: Nombre de la colección
            
        Returns:
            Dict con información de la colección
        """
        try:
            collection = self._get_or_create_collection(collection_name)
            count = collection.count()
            
            return {
                "name": collection_name,
                "count": count,
                "exists": True
            }
        except Exception:
            return {
                "name": collection_name,
                "count": 0,
                "exists": False
            }
    
    def list_collections(self) -> List[str]:
        """
        Lista todas las colecciones.
        
        Returns:
            Lista de nombres de colecciones
        """
        collections = self.client.list_collections()
        return [c.name for c in collections]
    
    def delete_collection(self, collection_name: str) -> bool:
        """
        Elimina una colección.
        
        Args:
            collection_name: Nombre de la colección
            
        Returns:
            True si se eliminó exitosamente
        """
        try:
            # Eliminar de caché
            if collection_name in self._collections_cache:
                del self._collections_cache[collection_name]
            
            # Eliminar de ChromaDB
            self.client.delete_collection(name=collection_name)
            print(f"🗑️ Colección eliminada: {collection_name}")
            return True
        except Exception as e:
            print(f"❌ Error eliminando colección {collection_name}: {e}")
            return False
    
    def reset(self) -> None:
        """
        Resetea toda la base de datos vectorial.
        
        ⚠️ CUIDADO: Elimina todas las colecciones
        """
        self._collections_cache.clear()
        self.client.reset()
        print("⚠️ Base de datos ChromaDB reseteada")
    
    def count_documents(self, collection_name: str) -> int:
        """
        Cuenta documentos en una colección.
        
        Args:
            collection_name: Nombre de la colección
            
        Returns:
            Número de documentos
        """
        try:
            collection = self._get_or_create_collection(collection_name)
            return collection.count()
        except Exception:
            return 0
    
    def get_all_documents(self, 
                         collection_name: str,
                         limit: int = 100) -> List[Dict]:
        """
        Obtiene todos los documentos de una colección.
        
        Args:
            collection_name: Nombre de la colección
            limit: Límite de documentos
            
        Returns:
            Lista de documentos con metadatos
        """
        collection = self._get_or_create_collection(collection_name)
        
        results = collection.get(limit=limit)
        
        documents = []
        for i, (doc, metadata, id_) in enumerate(zip(
            results.get("documents", []),
            results.get("metadatas", []),
            results.get("ids", [])
        )):
            documents.append({
                "id": id_,
                "document": doc,
                "metadata": metadata
            })
        
        return documents


# Instancia global del VectorStore
vector_store = VectorStore()
