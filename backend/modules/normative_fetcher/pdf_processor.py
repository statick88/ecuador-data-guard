# ============================================================================
# Ecuador Data Guard - PDF Processor
# ============================================================================

import os
import re
from typing import List, Dict, Optional, Tuple, Any
from dataclasses import dataclass, field
from pathlib import Path
import logging
import pypdf
from pypdf import PdfReader
import pdfplumber
from datetime import datetime

logger = logging.getLogger(__name__)


@dataclass
class ProcessedPage:
    """Página procesada"""
    page_num: int
    text: str
    clean_text: str
    has_tables: bool = False
    has_images: bool = False
    tables: List[List[List[str]]] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ProcessedDocument:
    """Documento procesado completo"""
    filename: str
    title: str
    total_pages: int
    raw_text: str
    clean_text: str
    articles: List[Dict[str, Any]]
    pages: List[ProcessedPage]
    metadata: Dict[str, Any]
    extraction_date: str
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "filename": self.filename,
            "title": self.title,
            "total_pages": self.total_pages,
            "raw_text_length": len(self.raw_text),
            "clean_text_length": len(self.clean_text),
            "articles_count": len(self.articles),
            "extraction_date": self.extraction_date,
            "metadata": self.metadata,
        }


class PDFProcessor:
    """
    Procesador de documentos PDF para normativa.
    
    Responsibilities:
    - Extraer texto de PDFs
    - Limpiar y normalizar texto
    - Detectar estructura (artículos, secciones)
    - Extraer tablas si las hay
    - Manejar diferentes tipos de PDFs
    
    Usage:
        processor = PDFProcessor()
        doc = await processor.process_file("/path/to/documento.pdf")
        articles = doc.articles
    """
    
    # Patrones para detectar estructura de normativa
    ARTICLE_PATTERNS = [
        r'Artículo\s+(\d+[\.\d]*)',
        r'Art\.\s*(\d+[\.\d]*)',
        r'^(\d+)[\.\)]',  # 1., 2., etc.
        r'^(\d+)\s',  # 1 al inicio de línea
    ]
    
    SECTION_PATTERNS = [
        r'^(TÍTULO| Capítulo| Sección| Libro| Parte)\s+[\w\s\d]+',
        r'^(\d+)\s+(TÍTULO|CAPÍTULO|SECCIÓN|LIBRO|PARTE)',
    ]
    
    def __init__(self, min_article_length: int = 50):
        """
        Inicializa el processor.
        
        Args:
            min_article_length: Longitud mínima para considerar un artículo
        """
        self.min_article_length = min_article_length
    
    async def process_file(self, file_path: str) -> ProcessedDocument:
        """
        Procesa un archivo PDF.
        
        Args:
            file_path: Ruta al archivo PDF
            
        Returns:
            ProcessedDocument con texto extraído y estructura
        """
        path = Path(file_path)
        
        if not path.exists():
            raise FileNotFoundError(f"Archivo no encontrado: {file_path}")
        
        logger.info(f"Procesando: {path.name}")
        
        # Extraer texto
        raw_text, pages = await self._extract_text(file_path)
        
        # Limpiar texto
        clean_text = self._clean_text(raw_text)
        
        # Detectar estructura (artículos)
        articles = self._extract_articles(clean_text)
        
        # Extraer metadatos
        metadata = await self._extract_metadata(file_path)
        
        # Crear documento procesado
        doc = ProcessedDocument(
            filename=path.name,
            title=metadata.get("title", path.stem),
            total_pages=len(pages),
            raw_text=raw_text,
            clean_text=clean_text,
            articles=articles,
            pages=pages,
            metadata=metadata,
            extraction_date=datetime.now().isoformat()
        )
        
        logger.info(
            f"✅ Procesado: {path.name} - "
            f"{doc.total_pages} páginas, {len(articles)} artículos"
        )
        
        return doc
    
    async def process_text(self, text: str, title: str = "Documento") -> ProcessedDocument:
        """
        Procesa texto directo (ya extraído).
        
        Args:
            text: Texto a procesar
            title: Título del documento
            
        Returns:
            ProcessedDocument
        """
        clean_text = self._clean_text(text)
        articles = self._extract_articles(clean_text)
        
        return ProcessedDocument(
            filename="",
            title=title,
            total_pages=1,
            raw_text=text,
            clean_text=clean_text,
            articles=articles,
            pages=[],
            metadata={"source": "text_input"},
            extraction_date=datetime.now().isoformat()
        )
    
    async def _extract_text(self, file_path: str) -> Tuple[str, List[ProcessedPage]]:
        """
        Extrae texto de un PDF usando múltiples métodos.
        
        Args:
            file_path: Ruta al PDF
            
        Returns:
            Tuple (texto completo, páginas procesadas)
        """
        pages_data = []
        full_text = ""
        
        # Método 1: pypdf (más rápido)
        try:
            reader = PdfReader(file_path)
            
            for i, page in enumerate(reader.pages, 1):
                try:
                    text = page.extract_text() or ""
                    full_text += text + "\n"
                    
                    pages_data.append(ProcessedPage(
                        page_num=i,
                        text=text,
                        clean_text=self._clean_text(text)
                    ))
                except Exception as e:
                    logger.warning(f"Error en página {i} con pypdf: {e}")
                    pages_data.append(ProcessedPage(
                        page_num=i,
                        text="",
                        clean_text=""
                    ))
            
            # Si el texto extraído es muy corto, intentar con pdfplumber
            if len(full_text) < 1000:
                logger.info("Texto muy corto, intentando con pdfplumber...")
                full_text = self._extract_with_pdfplumber(file_path)
                pages_data = self._rebuild_pages(full_text)
                
        except Exception as e:
            logger.warning(f"pypdf falló, intentando pdfplumber: {e}")
            full_text = self._extract_with_pdfplumber(file_path)
            pages_data = self._rebuild_pages(full_text)
        
        return full_text, pages_data
    
    def _extract_with_pdfplumber(self, file_path: str) -> str:
        """Extrae texto usando pdfplumber (mejor para PDFs complejos)."""
        text = ""
        
        try:
            with pdfplumber.open(file_path) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text() or ""
                    tables = page.extract_tables()
                    
                    if tables:
                        # Incluir texto de tablas
                        for table in tables:
                            if table:
                                for row in table:
                                    if row:
                                        text += " | ".join(str(cell) for cell in row if cell) + "\n"
                    
                    text += page_text + "\n"
                    
        except Exception as e:
            logger.error(f"pdfplumber también falló: {e}")
        
        return text
    
    def _rebuild_pages(self, full_text: str) -> List[ProcessedPage]:
        """Rebuild pages cuando solo tenemos texto completo."""
        # Dividir aproximadamente por párrafos
        paragraphs = full_text.split("\n\n")
        
        pages = []
        current_page = []
        current_text = ""
        
        for para in paragraphs:
            if len(current_text) + len(para) < 5000:  # ~5KB por página
                current_text += para + "\n\n"
            else:
                if current_text:
                    pages.append(ProcessedPage(
                        page_num=len(pages) + 1,
                        text=current_text,
                        clean_text=self._clean_text(current_text)
                    ))
                current_text = para + "\n\n"
        
        # Añadir última página
        if current_text:
            pages.append(ProcessedPage(
                page_num=len(pages) + 1,
                text=current_text,
                clean_text=self._clean_text(current_text)
            ))
        
        return pages if pages else [
            ProcessedPage(
                page_num=1,
                text=full_text,
                clean_text=self._clean_text(full_text)
            )
        ]
    
    def _clean_text(self, text: str) -> str:
        """
        Limpia y normaliza el texto extraído.
        
        Args:
            text: Texto sucio
            
        Returns:
            Texto limpio
        """
        if not text:
            return ""
        
        # Normalizar saltos de línea
        text = re.sub(r'\r\n', '\n', text)
        text = re.sub(r'\n{3,}', '\n\n', text)  # Máximo 2 saltos de línea
        
        # Eliminar caracteres especiales sobrantes
        text = re.sub(r'[ \t]+', ' ', text)  # Múltiples espacios
        text = re.sub(r'\n[ \t]+', '\n', text)  # Espacios al inicio de línea
        
        # Eliminar páginas duplicadas (común en PDFs)
        lines = text.split('\n')
        unique_lines = []
        last_line = ""
        
        for line in lines:
            # Si es muy similar a la anterior, skip
            if line.strip() and (not last_line or 
                self._similarity(line.strip(), last_line.strip()) < 0.8):
                unique_lines.append(line.strip())
                last_line = line.strip()
        
        # Eliminar líneas muy cortas o vacías
        unique_lines = [l for l in unique_lines if len(l) > 3]
        
        return "\n".join(unique_lines)
    
    def _similarity(self, s1: str, s2: str) -> float:
        """Calcula similitud entre dos strings."""
        if not s1 or not s2:
            return 0.0
        
        set1 = set(s1.lower().split())
        set2 = set(s2.lower().split())
        
        if not set1 or not set2:
            return 0.0
        
        intersection = len(set1 & set2)
        union = len(set1 | set2)
        
        return intersection / union if union > 0 else 0.0
    
    def _extract_articles(self, text: str) -> List[Dict[str, Any]]:
        """
        Extrae artículos del texto.
        
        Args:
            text: Texto limpio
            
        Returns:
            Lista de artículos detectados
        """
        articles = []
        
        # Dividir por números de artículo
        # Usar patrón que capture "Artículo X" o "Art. X" o solo "X."
        article_splits = re.split(
            r'(?=Artículo\s+\d+[\.\d]*)|(?=Art\.\s*\d+)|(?=\n\d+[\.\)])',
            text
        )
        
        current_article = None
        current_content = []
        
        for i, part in enumerate(article_splits):
            part = part.strip()
            if not part:
                continue
            
            # Buscar número de artículo
            match = re.search(
                r'(?:Artículo\s+|Art\.\s*)(\d+[\.\d]*)',
                part
            )
            
            if match:
                # Guardar artículo anterior
                if current_article:
                    content = "\n".join(current_content).strip()
                    if len(content) >= self.min_article_length:
                        articles.append({
                            "numero": current_article,
                            "content": content,
                            "words": len(content.split()),
                        })
                
                # Iniciar nuevo artículo
                current_article = match.group(1)
                # Remover la línea del número del contenido
                content_lines = part.split('\n')[1:]
                current_content = [l for l in content_lines if l.strip()]
            else:
                if current_article:
                    current_content.append(part)
        
        # Guardar último artículo
        if current_article:
            content = "\n".join(current_content).strip()
            if len(content) >= self.min_article_length:
                articles.append({
                    "numero": current_article,
                    "content": content,
                    "words": len(content.split()),
                })
        
        # Si no encontró artículos, intentar con párrafos
        if not articles:
            paragraphs = [p.strip() for p in text.split('\n\n') if len(p) > 100]
            for i, para in enumerate(paragraphs[:100], 1):  # Máximo 100 párrafos
                articles.append({
                    "numero": str(i),
                    "content": para,
                    "words": len(para.split()),
                })
        
        logger.info(f"Extraídos {len(articles)} artículos/secciones")
        return articles
    
    async def _extract_metadata(self, file_path: str) -> Dict[str, Any]:
        """
        Extrae metadatos del PDF.
        
        Args:
            file_path: Ruta al PDF
            
        Returns:
            Dict con metadatos
        """
        metadata = {}
        
        try:
            reader = PdfReader(file_path)
            
            # Metadatos básicos
            if reader.metadata:
                metadata = {
                    "title": str(reader.metadata.get("/Title", "")),
                    "author": str(reader.metadata.get("/Author", "")),
                    "subject": str(reader.metadata.get("/Subject", "")),
                    "creator": str(reader.metadata.get("/Creator", "")),
                    "producer": str(reader.metadata.get("/Producer", "")),
                    "creation_date": str(reader.metadata.get("/CreationDate", "")),
                    "mod_date": str(reader.metadata.get("/ModDate", "")),
                    "page_count": len(reader.pages),
                }
            
            # Calcular estadísticas
            text_sample = ""
            for i, page in enumerate(reader.pages[:5]):  # Primeros 5 páginas
                text = page.extract_text() or ""
                text_sample += text
                if len(text_sample) > 10000:
                    break
            
            metadata["word_count_estimate"] = len(text_sample.split())
            metadata["has_encryption"] = reader.is_encrypted
            
        except Exception as e:
            logger.warning(f"No se pudieron extraer metadatos: {e}")
        
        return metadata
    
    def extract_specific_article(
        self, 
        doc: ProcessedDocument, 
        article_num: str
    ) -> Optional[str]:
        """
        Extrae un artículo específico del documento.
        
        Args:
            doc: Documento procesado
            article_num: Número de artículo a buscar
            
        Returns:
            Contenido del artículo o None
        """
        for article in doc.articles:
            if article["numero"] == article_num:
                return article["content"]
        
        # Buscar coincidencias parciales
        for article in doc.articles:
            if article_num in article["numero"]:
                return article["content"]
        
        return None
    
    def search_in_articles(
        self, 
        doc: ProcessedDocument, 
        query: str,
        case_sensitive: bool = False
    ) -> List[Dict[str, Any]]:
        """
        Busca en los artículos del documento.
        
        Args:
            doc: Documento procesado
            query: Query de búsqueda
            case_sensitive: Búsqueda sensible a mayúsculas
            
        Returns:
            Lista de matches con artículo y posición
        """
        results = []
        
        flags = 0 if case_sensitive else re.IGNORECASE
        
        for article in doc.articles:
            matches = list(re.finditer(query, article["content"], flags))
            
            if matches:
                results.append({
                    "article_num": article["numero"],
                    "matches_count": len(matches),
                    "contexts": [
                        article["content"][max(0, m.start()-50):m.end()+50]
                        for m in matches[:3]  # Máximo 3 contextos
                    ]
                })
        
        return results
    
    def get_document_summary(self, doc: ProcessedDocument) -> Dict[str, Any]:
        """
        Genera resumen del documento.
        
        Args:
            doc: Documento procesado
            
        Returns:
            Resumen del documento
        """
        return {
            "title": doc.title,
            "filename": doc.filename,
            "total_pages": doc.total_pages,
            "total_articles": len(doc.articles),
            "total_words": sum(a["words"] for a in doc.articles),
            "average_article_length": sum(a["words"] for a in doc.articles) / len(doc.articles) if doc.articles else 0,
            "extraction_date": doc.extraction_date,
            "metadata": doc.metadata,
        }


# Instancia global
pdf_processor = PDFProcessor()
