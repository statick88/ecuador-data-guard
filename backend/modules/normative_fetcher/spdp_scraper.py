# ============================================================================
# Ecuador Data Guard - SPDP Scraper
# ============================================================================

import os
import re
import asyncio
import aiohttp
import httpx
from dataclasses import dataclass, field
from typing import List, Dict, Optional, Any
from datetime import datetime
from pathlib import Path
import hashlib
from urllib.parse import urljoin, urlparse
import logging

logger = logging.getLogger(__name__)


@dataclass
class NormativeDocument:
    """Metadatos de documento normativo"""
    titulo: str
    url: str
    tipo: str  # "ley", "resolucion", "guia", "circular"
    fecha_publicacion: str
    descripcion: str
    formato: str = "pdf"
    downloaded: bool = False
    local_path: Optional[str] = None
    checksum: Optional[str] = None
    tamano_bytes: int = 0
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "titulo": self.titulo,
            "url": self.url,
            "tipo": self.tipo,
            "fecha_publicacion": self.fecha_publicacion,
            "descripcion": self.descripcion,
            "formato": self.formato,
            "downloaded": self.downloaded,
            "local_path": self.local_path,
            "checksum": self.checksum,
            "tamano_bytes": self.tamano_bytes,
        }


class SPDPScraper:
    """
    Scraper para obtener documentos oficiales de la SPDP.
    
    Responsibilities:
    - Descargar documentos de la SPDP
    - Mantener base de datos de documentos conocidos
    - Verificar integridad de archivos
    - Notificar nuevos documentos
    
    Usage:
        scraper = SPDPScraper()
        documents = scraper.get_known_documents()
        downloaded = await scraper.download_all_documents(save_dir="./data/normative")
    """
    
    # URLs oficiales de la SPDP
    BASE_URL = "https://www.spdp.gob.ec"
    NORMATIVA_URL = f"{BASE_URL}/normativa"
    
    # Documentos oficiales conocidos (URLs directas cuando estén disponibles)
    KNOWN_DOCUMENTS = {
        "LOPDP": {
            "url": "https://www.spdp.gob.ec/wp-content/uploads/2023/10/LOPDP.pdf",
            "titulo": "Ley Orgánica de Protección de Datos Personales",
            "tipo": "ley",
            "fecha_publicacion": "2023-05-25",
            "descripcion": "Ley principal de protección de datos en Ecuador",
            "formato": "pdf"
        },
        "RES-0003-R": {
            "url": "https://www.spdp.gob.ec/wp-content/uploads/2024/12/SPDP-SPD-2025-0003-R.pdf",
            "titulo": "Resolución SPDP-SPD-2025-0003-R: Guía de Gestión de Riesgos",
            "tipo": "resolucion",
            "fecha_publicacion": "2025-01-15",
            "descripcion": "Guía para la gestión de riesgos y evaluación de impacto",
            "formato": "pdf"
        },
        "RES-0028-R": {
            "url": "https://www.spdp.gob.ec/wp-content/uploads/2024/12/SPDP-SPD-2025-0028-R.pdf",
            "titulo": "Resolución SPDP-SPD-2025-0028-R: Reglamento del DPD",
            "tipo": "resolucion",
            "fecha_publicacion": "2025-01-20",
            "descripcion": "Reglamento del Delegado de Protección de Datos",
            "formato": "pdf"
        },
        "RES-0040-R": {
            "url": "https://www.spdp.gob.ec/wp-content/uploads/2024/12/SPDP-SPD-2025-0040-R.pdf",
            "titulo": "Resolución SPDP-SPD-2025-0040-R: Privacidad desde el Diseño",
            "tipo": "resolucion",
            "fecha_publicacion": "2025-01-25",
            "descripcion": "Implementación de privacidad desde el diseño",
            "formato": "pdf"
        },
        "GUIA-RAT": {
            "url": "https://www.spdp.gob.ec/wp-content/uploads/2024/06/Guia-RAT.pdf",
            "titulo": "Guía para el Registro de Actividades de Tratamiento",
            "tipo": "guia",
            "fecha_publicacion": "2024-06-15",
            "descripcion": " guía práctica para elaborar el RAT",
            "formato": "pdf"
        },
        "GUIA-ARCO": {
            "url": "https://www.spdp.gob.ec/wp-content/uploads/2024/06/Guia-ARCO.pdf",
            "titulo": "Guía para el ejercicio de derechos ARCO-PAL",
            "tipo": "guia",
            "fecha_publicacion": "2024-06-20",
            "descripcion": " guía para ejercer derechos de acceso, rectificación, cancelación y oposición",
            "formato": "pdf"
        },
        "FORMATO-RAT": {
            "url": "https://www.spdp.gob.ec/wp-content/uploads/2024/06/Formato-RAT.xlsx",
            "titulo": "Formato estándar para el RAT",
            "tipo": "formato",
            "fecha_publicacion": "2024-06-25",
            "descripcion": "Archivo Excel con formato estándar para el RAT",
            "formato": "xlsx"
        },
    }
    
    def __init__(self, save_dir: str = "./backend/data/normative"):
        """
        Inicializa el scraper.
        
        Args:
            save_dir: Directorio para guardar documentos descargados
        """
        self.save_dir = Path(save_dir)
        self.save_dir.mkdir(parents=True, exist_ok=True)
        
        # Base de datos de documentos conocidos
        self.documents_db: Dict[str, NormativeDocument] = {}
        self._load_known_documents()
    
    def _load_known_documents(self) -> None:
        """Carga documentos conocidos a la base de datos."""
        for doc_id, info in self.KNOWN_DOCUMENTS.items():
            self.documents_db[doc_id] = NormativeDocument(
                titulo=info["titulo"],
                url=info["url"],
                tipo=info["tipo"],
                fecha_publicacion=info["fecha_publicacion"],
                descripcion=info["descripcion"],
                formato=info["formato"]
            )
        logger.info(f"Cargados {len(self.documents_db)} documentos conocidos")
    
    def get_known_documents(self) -> List[NormativeDocument]:
        """Obtiene lista de documentos conocidos."""
        return list(self.documents_db.values())
    
    def get_document_by_id(self, doc_id: str) -> Optional[NormativeDocument]:
        """Obtiene un documento por su ID."""
        return self.documents_db.get(doc_id)
    
    def get_documents_by_type(self, doc_type: str) -> List[NormativeDocument]:
        """Obtiene documentos por tipo."""
        return [
            doc for doc in self.documents_db.values()
            if doc.tipo == doc_type
        ]
    
    async def download_document(
        self, 
        doc_id: str,
        session: aiohttp.ClientSession = None
    ) -> NormativeDocument:
        """
        Descarga un documento específico.
        
        Args:
            doc_id: ID del documento a descargar
            session: Sesión de aiohttp (opcional)
            
        Returns:
            NormativeDocument con información del archivo descargado
            
        Raises:
            ValueError: Si el documento no existe
            Exception: Si hay error al descargar
        """
        if doc_id not in self.documents_db:
            raise ValueError(f"Documento {doc_id} no encontrado")
        
        doc = self.documents_db[doc_id]
        
        # Determinar nombre de archivo
        ext = self._get_extension(doc.formato)
        filename = f"{doc_id}{ext}"
        file_path = self.save_dir / filename
        
        # Usar sesión proporcionada o crear nueva
        own_session = session is None
        if own_session:
            session = aiohttp.ClientSession(
                timeout=aiohttp.ClientTimeout(total=300)
            )
        
        try:
            async with session.get(doc.url) as response:
                if response.status != 200:
                    raise Exception(f"HTTP {response.status}")
                
                content = await response.read()
                
                # Guardar archivo
                with open(file_path, "wb") as f:
                    f.write(content)
                
                # Calcular checksum
                checksum = hashlib.sha256(content).hexdigest()
                
                # Actualizar documento
                doc.downloaded = True
                doc.local_path = str(file_path)
                doc.checksum = checksum
                doc.tamano_bytes = len(content)
                
                logger.info(f"✅ Descargado: {doc.titulo} ({len(content)} bytes)")
                
                return doc
                
        finally:
            if own_session:
                await session.close()
    
    async def download_all_documents(
        self, 
        doc_types: List[str] = None,
        progress_callback: callable = None
    ) -> List[NormativeDocument]:
        """
        Descarga todos los documentos.
        
        Args:
            doc_types: Tipos de documentos a descargar (None = todos)
            progress_callback: Función callback(progress, current, total)
            
        Returns:
            Lista de documentos descargados
        """
        # Filtrar documentos
        if doc_types is None:
            docs_to_download = list(self.documents_db.values())
        else:
            docs_to_download = [
                doc for doc in self.documents_db.values()
                if doc.tipo in doc_types
            ]
        
        total = len(docs_to_download)
        downloaded = []
        
        # Crear sesión compartida
        async with aiohttp.ClientSession(
            timeout=aiohttp.ClientTimeout(total=300)
        ) as session:
            for i, doc in enumerate(docs_to_download, 1):
                try:
                    if not doc.downloaded:
                        await self.download_document(doc.id, session)
                    
                    downloaded.append(doc)
                    
                    if progress_callback:
                        progress_callback(i, doc.titulo, total)
                    else:
                        logger.info(f"Progress: {i}/{total} - {doc.titulo}")
                        
                except Exception as e:
                    logger.error(f"❌ Error descargando {doc.titulo}: {e}")
                    downloaded.append(doc)  # Agregar aunque haya fallado
        
        return downloaded
    
    async def check_for_updates(self) -> List[NormativeDocument]:
        """
        Verifica si hay nuevos documentos o actualizaciones.
        
        Returns:
            Lista de documentos que podrían ser nuevos/actualizados
        """
        # Esta función es un placeholder ya que la SPDP no tiene API pública
        # En el futuro, se podría implementar scraping de la página
        
        updates = []
        
        for doc in self.documents_db.values():
            # Verificar si el archivo local está actualizado
            if doc.downloaded and doc.local_path:
                local_path = Path(doc.local_path)
                if local_path.exists():
                    # Verificar checksum
                    with open(local_path, "rb") as f:
                        local_checksum = hashlib.sha256(f.read()).hexdigest()
                    
                    if local_checksum != doc.checksum:
                        updates.append(doc)
        
        return updates
    
    async def scrape_normativa_page(self) -> List[NormativeDocument]:
        """
        Scrapea la página de normativa para encontrar documentos adicionales.
        
        Returns:
            Lista de documentos encontrados
        """
        found_docs = []
        
        try:
            async with aiohttp.ClientSession(
                timeout=aiohttp.ClientTimeout(total=30)
            ) as session:
                async with session.get(self.NORMATIVA_URL) as response:
                    if response.status != 200:
                        logger.warning(f"No se pudo acceder a {self.NORMATIVA_URL}")
                        return found_docs
                    
                    html = await response.text()
                    
                    # Buscar enlaces a PDFs
                    pdf_links = re.findall(
                        r'href="([^"]*\.pdf[^"]*)"',
                        html,
                        re.IGNORECASE
                    )
                    
                    for link in pdf_links:
                        full_url = urljoin(self.BASE_URL, link)
                        
                        # Verificar si ya existe
                        if not any(d.url == full_url for d in self.documents_db.values()):
                            # Extraer información del enlace
                            title_match = re.search(
                                r'>([^<]+\.pdf[^<]*)<',
                                html[html.find(link):html.find(link)+500]
                            )
                            
                            title = title_match.group(1) if title_match else "Documento PDF"
                            
                            # Crear documento
                            doc = NormativeDocument(
                                titulo=title,
                                url=full_url,
                                tipo="desconocido",
                                fecha_publicacion="",
                                descripcion="Encontrado en scrapeo"
                            )
                            
                            found_docs.append(doc)
                            
        except Exception as e:
            logger.error(f"Error scrapeando {self.NORMATIVA_URL}: {e}")
        
        return found_docs
    
    def get_database_status(self) -> Dict[str, Any]:
        """Obtiene estado de la base de datos de documentos."""
        total = len(self.documents_db)
        downloaded = sum(1 for d in self.documents_db.values() if d.downloaded)
        
        by_type = {}
        for doc in self.documents_db.values():
            by_type[doc.tipo] = by_type.get(doc.tipo, 0) + 1
        
        return {
            "total_documents": total,
            "downloaded": downloaded,
            "pending": total - downloaded,
            "download_percentage": (downloaded / total * 100) if total > 0 else 0,
            "by_type": by_type,
            "save_directory": str(self.save_dir)
        }
    
    def _get_extension(self, formato: str) -> str:
        """Obtiene extensión de archivo."""
        format_map = {
            "pdf": ".pdf",
            "xlsx": ".xlsx",
            "docx": ".docx",
            "html": ".html",
        }
        return format_map.get(formato, ".pdf")
    
    def cleanup_downloaded(self, keep_recent: int = 10) -> int:
        """
        Limpia documentos descargados antiguos.
        
        Args:
            keep_recent: Número de documentos recientes a mantener
            
        Returns:
            Número de archivos eliminados
        """
        downloaded_docs = [
            (doc, Path(doc.local_path)) 
            for doc in self.documents_db.values() 
            if doc.downloaded and doc.local_path
        ]
        
        # Ordenar por fecha (usando checksum como proxy)
        downloaded_docs.sort(key=lambda x: x[0].checksum, reverse=True)
        
        # Eliminar antiguos
        removed = 0
        for doc, path in downloaded_docs[keep_recent:]:
            try:
                if path.exists():
                    path.unlink()
                doc.downloaded = False
                doc.local_path = None
                doc.checksum = None
                removed += 1
            except Exception as e:
                logger.error(f"Error eliminando {path}: {e}")
        
        return removed


# Instancia global
spdp_scraper = SPDPScraper()
