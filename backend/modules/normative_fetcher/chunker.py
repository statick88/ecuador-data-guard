# ============================================================================
# Ecuador Data Guard - Document Chunker
# ============================================================================

import re
from typing import List, Dict, Optional, Any
from dataclasses import dataclass
from datetime import datetime
import hashlib
import logging

logger = logging.getLogger(__name__)


@dataclass
class DocumentChunk:
    """Chunk de documento para vectorización"""
    chunk_id: str
    text: str
    metadata: Dict[str, Any]
    doc_id: str
    chunk_type: str  # "article", "section", "title"
    start_char: int
    end_char: int
    word_count: int
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "chunk_id": self.chunk_id,
            "text": self.text,
            "metadata": self.metadata,
            "doc_id": self.doc_id,
            "chunk_type": self.chunk_type,
            "start_char": self.start_char,
            "end_char": self.end_char,
            "word_count": self.word_count,
        }
    
    def to_embedding_dict(self) -> Dict[str, Any]:
        """Prepara para embedding"""
        return {
            "id": self.chunk_id,
            "text": self.text,
            "metadata": self.metadata,
        }


class DocumentChunker:
    """
    Chunker inteligente para documentos normativos.
    
    Responsibilities:
    - Dividir documentos en chunks semánticos
    - Preservar contexto y metadatos
    - Manejar diferentes tipos de documentos
    - Generar IDs únicos para chunks
    
    Usage:
        chunker = DocumentChunker()
        chunks = chunker.chunk_document(
            text=document_text,
            doc_id="LOPDP",
            doc_metadata={"title": "Ley Orgánica de Protección de Datos", ...}
        )
    """
    
    # Tipos de documentos y sus patrones
    DOCUMENT_PATTERNS = {
        "ley": {
            "title_patterns": [
                r'^#+\s*(.+)$',
                r'^(?:LEY|LEY ORGÁNICA)\s+.*?DE\s+.*?(?:PROTECCIÓN|DATOS)',
            ],
            "article_patterns": [
                r'Artículo\s+(\d+[\.\d]*)',
                r'Art\.\s*(\d+[\.\d]*)',
                r'^(\d+)[\.\)]\s+',
            ],
            "section_patterns": [
                r'^(TÍTULO|Chapter)\s+[\w\s\d]+',
                r'^(CAPÍTULO|Chapter)\s+[\w\s\d]+',
                r'^(Sección|Section)\s+[\w\s\d]+',
            ],
        },
        "resolucion": {
            "title_patterns": [
                r'^#+\s*(.+)$',
                r'RESOLUCIÓN\s+SPDP[‑-]?SP[QD][‑-]?\d{4}[‑-]?\d{3}[‑-]?R',
            ],
            "article_patterns": [
                r'Artículo\s+(\d+[\.\d]*)',
                r'^(\d+)[\.\)]\s+',
                r'^(\d+)\s+[\.\-]',
            ],
            "section_patterns": [
                r'^(CONSIDERANDO|Resuelve|Disposiciones)',
                r'^(\d+)\.\s+(?:CONSIDERANDO|Resuelve)',
            ],
        },
        "guia": {
            "title_patterns": [
                r'^#+\s*(.+)$',
                r'^GU(?:Í|I)A\s+(?:PARA|DE)?\s*.*',
            ],
            "article_patterns": [
                r'(\d+[\.\d]*)[\.\)]\s+',
                r'^(\d+)\.\s+',
            ],
            "section_patterns": [
                r'^\d+\.\s+\w+',  # 1. Introducción
                r'^(?:Objetivo|Alcance|Definiciones|Aplicación)',
            ],
        },
    }
    
    # Configuración de chunking
    DEFAULT_CHUNK_SIZE = 1000  # Tokens aproximados
    DEFAULT_CHUNK_OVERLAP = 100  # Tokens de solapamiento
    
    def __init__(
        self, 
        chunk_size: int = None,
        chunk_overlap: int = None,
        max_chunk_size: int = 2000
    ):
        """
        Inicializa el chunker.
        
        Args:
            chunk_size: Tamaño objetivo de chunks (tokens)
            chunk_overlap: Solapamiento entre chunks
            max_chunk_size: Tamaño máximo de chunk
        """
        self.chunk_size = chunk_size or self.DEFAULT_CHUNK_SIZE
        self.chunk_overlap = chunk_overlap or self.DEFAULT_CHUNK_OVERLAP
        self.max_chunk_size = max_chunk_size
    
    def chunk_document(
        self,
        text: str,
        doc_id: str,
        doc_metadata: Dict[str, Any],
        doc_type: str = "general"
    ) -> List[DocumentChunk]:
        """
        Divide un documento en chunks semánticos.
        
        Args:
            text: Texto completo del documento
            doc_id: Identificador único del documento
            doc_metadata: Metadatos del documento
            doc_type: Tipo de documento (ley, resolucion, guia)
            
        Returns:
            Lista de chunks
        """
        patterns = self.DOCUMENT_PATTERNS.get(
            doc_type, 
            self.DOCUMENT_PATTERNS["guia"]  # Default
        )
        
        chunks = []
        current_position = 0
        
        # Dividir por artículos/secciones
        article_splits = self._split_by_articles(text, patterns)
        
        for i, (article_num, article_text, start, end) in enumerate(article_splits):
            # Crear chunk para el artículo
            if len(article_text) > self.max_chunk_size:
                # Dividir artículo largo
                sub_chunks = self._split_long_text(
                    article_text, 
                    start + current_position,
                    doc_id,
                    doc_metadata,
                    article_num
                )
                chunks.extend(sub_chunks)
            else:
                chunk = self._create_chunk(
                    text=article_text,
                    doc_id=doc_id,
                    doc_metadata=doc_metadata,
                    chunk_type="article",
                    start_char=start + current_position,
                    article_num=article_num
                )
                chunks.append(chunk)
        
        # Si no encontró artículos, usar chunking por párrafos
        if not chunks:
            chunks = self._chunk_by_paragraphs(
                text, doc_id, doc_metadata
            )
        
        logger.info(f"Generados {len(chunks)} chunks para {doc_id}")
        return chunks
    
    def _split_by_articles(
        self, 
        text: str, 
        patterns: Dict[str, List[str]]
    ) -> List[tuple]:
        """
        Divide texto por artículos usando patrones.
        
        Returns:
            Lista de tuplas (numero, texto, posicion_inicio, posicion_fin)
        """
        splits = []
        
        # Buscar patrones de artículo
        article_pattern = patterns["article_patterns"][0] if patterns["article_patterns"] else r'Artículo\s+(\d+)'
        
        # Encontrar todas las posiciones de artículos
        positions = []
        for match in re.finditer(article_pattern, text, re.IGNORECASE | re.MULTILINE):
            positions.append((match.start(), match.group(1)))
        
        if not positions:
            # Intentar con otros patrones
            for pattern in patterns["article_patterns"][1:]:
                for match in re.finditer(pattern, text, re.IGNORECASE | re.MULTILINE):
                    positions.append((match.start(), match.group(1)))
                if positions:
                    break
        
        if positions:
            # Ordenar por posición
            positions.sort(key=lambda x: x[0])
            
            for i, (start, article_num) in enumerate(positions):
                end = positions[i + 1][0] if i + 1 < len(positions) else len(text)
                article_text = text[start:end].strip()
                
                if len(article_text) > 50:  # Mínimo 50 caracteres
                    splits.append((article_num, article_text, start, end))
        else:
            # No encontró artículos, devolver texto completo
            splits.append(("1", text, 0, len(text)))
        
        return splits
    
    def _split_long_text(
        self,
        text: str,
        global_start: int,
        doc_id: str,
        doc_metadata: Dict[str, Any],
        article_num: str
    ) -> List[DocumentChunk]:
        """
        Divide texto largo en chunks más pequeños.
        
        Args:
            text: Texto a dividir
            global_start: Posición global de inicio
            doc_id: ID del documento
            doc_metadata: Metadatos
            article_num: Número de artículo
            
        Returns:
            Lista de sub-chunks
        """
        chunks = []
        
        # Dividir por oraciones
        sentences = re.split(r'(?<=[.!?])\s+', text)
        
        current_chunk = []
        current_size = 0
        start_pos = 0
        
        for i, sentence in enumerate(sentences):
            sentence_size = len(sentence.split())
            
            if current_size + sentence_size > self.chunk_size and current_chunk:
                # Crear chunk
                chunk_text = " ".join(current_chunk)
                start_global = global_start + start_pos
                
                chunk = self._create_chunk(
                    text=chunk_text,
                    doc_id=doc_id,
                    doc_metadata=doc_metadata,
                    chunk_type="article_chunk",
                    start_char=start_global,
                    article_num=f"{article_num}.{len(chunks)+1}",
                    chunk_index=len(chunks)
                )
                chunks.append(chunk)
                
                # Mantener solapamiento
                overlap_text = " ".join(current_chunk[-self._get_overlap_sentences(current_chunk):])
                current_chunk = [overlap_text] if overlap_text else []
                current_size = len(overlap_text.split())
                start_pos = text.find(overlap_text, start_pos) if overlap_text else start_pos
            
            current_chunk.append(sentence)
            current_size += sentence_size
            start_pos = text.find(sentence, start_pos) if start_pos == 0 else start_pos
        
        # Último chunk
        if current_chunk:
            chunk_text = " ".join(current_chunk)
            chunk = self._create_chunk(
                text=chunk_text,
                doc_id=doc_id,
                doc_metadata=doc_metadata,
                chunk_type="article_chunk",
                start_char=global_start + start_pos,
                article_num=f"{article_num}.{len(chunks)+1}",
                chunk_index=len(chunks)
            )
            chunks.append(chunk)
        
        return chunks
    
    def _get_overlap_sentences(self, sentences: List[str]) -> List[str]:
        """Obtiene oraciones para solapamiento."""
        overlap_size = self._get_overlap_tokens()
        words_count = 0
        overlap_sentences = []
        
        for sentence in reversed(sentences):
            sentence_words = len(sentence.split())
            if words_count + sentence_words <= overlap_size:
                overlap_sentences.insert(0, sentence)
                words_count += sentence_words
            else:
                break
        
        return overlap_sentences
    
    def _get_overlap_tokens(self) -> int:
        """Convierte solapamiento en tokens a palabras."""
        return int(self.chunk_overlap * 0.75)  # Aproximación
    
    def _create_chunk(
        self,
        text: str,
        doc_id: str,
        doc_metadata: Dict[str, Any],
        chunk_type: str,
        start_char: int,
        article_num: str = None,
        chunk_index: int = None
    ) -> DocumentChunk:
        """
        Crea un chunk con metadatos.
        
        Args:
            text: Texto del chunk
            doc_id: ID del documento
            doc_metadata: Metadatos del documento
            chunk_type: Tipo de chunk
            start_char: Posición de inicio
            article_num: Número de artículo
            chunk_index: Índice del chunk
            
        Returns:
            DocumentChunk creado
        """
        # Generar ID único
        content_hash = hashlib.md5(f"{doc_id}_{article_num}_{start_char}".encode()).hexdigest()[:12]
        chunk_id = f"{doc_id}_{article_num or 'chunk'}_{chunk_index or 0}_{content_hash}"
        
        # Construir metadatos
        metadata = {
            **doc_metadata,
            "article_num": article_num,
            "chunk_type": chunk_type,
            "chunk_index": chunk_index,
            "text_preview": text[:200] + "..." if len(text) > 200 else text,
        }
        
        return DocumentChunk(
            chunk_id=chunk_id,
            text=text,
            metadata=metadata,
            doc_id=doc_id,
            chunk_type=chunk_type,
            start_char=start_char,
            end_char=start_char + len(text),
            word_count=len(text.split())
        )
    
    def _chunk_by_paragraphs(
        self,
        text: str,
        doc_id: str,
        doc_metadata: Dict[str, Any]
    ) -> List[DocumentChunk]:
        """
        Chunking de respaldo por párrafos.
        
        Args:
            text: Texto a dividir
            doc_id: ID del documento
            doc_metadata: Metadatos
            
        Returns:
            Lista de chunks
        """
        # Dividir por párrafos vacíos
        paragraphs = [p.strip() for p in text.split('\n\n') if p.strip()]
        
        chunks = []
        current_text = []
        current_size = 0
        start_pos = 0
        
        for i, para in enumerate(paragraphs):
            para_size = len(para.split())
            
            if current_size + para_size > self.chunk_size and current_text:
                chunk_text = "\n\n".join(current_text)
                start_global = text.find(chunk_text, start_pos)
                
                chunk = self._create_chunk(
                    text=chunk_text,
                    doc_id=doc_id,
                    doc_metadata=doc_metadata,
                    chunk_type="paragraph",
                    start_char=start_global,
                    article_num=str(i + 1),
                    chunk_index=len(chunks)
                )
                chunks.append(chunk)
                
                current_text = []
                current_size = 0
                start_pos = start_global + len(chunk_text)
            
            current_text.append(para)
            current_size += para_size
        
        # Último chunk
        if current_text:
            chunk_text = "\n\n".join(current_text)
            start_global = text.find(chunk_text, start_pos)
            
            chunk = self._create_chunk(
                text=chunk_text,
                doc_id=doc_id,
                doc_metadata=doc_metadata,
                chunk_type="paragraph",
                start_char=start_global,
                article_num=str(len(chunks) + 1),
                chunk_index=len(chunks)
            )
            chunks.append(chunk)
        
        return chunks
    
    def create_metadata_chunks(
        self,
        doc_id: str,
        doc_metadata: Dict[str, Any],
        articles: List[Dict[str, Any]]
    ) -> List[DocumentChunk]:
        """
        Crea chunks de metadatos (índice, resumen).
        
        Args:
            doc_id: ID del documento
            doc_metadata: Metadatos base
            articles: Lista de artículos
            
        Returns:
            Lista de chunks de metadatos
        """
        chunks = []
        
        # Crear índice
        index_text = f"Índice del documento {doc_metadata.get('title', doc_id)}:\n\n"
        for article in articles[:50]:  # Máximo 50 artículos
            index_text += f"- Artículo {article['numero']}: {article['words']} palabras\n"
        
        index_chunk = self._create_chunk(
            text=index_text,
            doc_id=doc_id,
            doc_metadata={
                **doc_metadata,
                "is_index": True
            },
            chunk_type="index",
            start_char=0,
            article_num="index"
        )
        chunks.append(index_chunk)
        
        # Crear resumen si hay muchos artículos
        if len(articles) > 10:
            summary = self._generate_summary(doc_id, doc_metadata, articles)
            summary_chunk = self._create_chunk(
                text=summary,
                doc_id=doc_id,
                doc_metadata={
                    **doc_metadata,
                    "is_summary": True
                },
                chunk_type="summary",
                start_char=0,
                article_num="summary"
            )
            chunks.append(summary_chunk)
        
        return chunks
    
    def _generate_summary(
        self,
        doc_id: str,
        doc_metadata: Dict[str, Any],
        articles: List[Dict[str, Any]]
    ) -> str:
        """Genera resumen del documento."""
        total_words = sum(a["words"] for a in articles)
        avg_words = total_words / len(articles) if articles else 0
        
        return f"""Resumen del documento: {doc_metadata.get('title', doc_id)}

- Total de artículos: {len(articles)}
- Total de palabras: {total_words}
- Promedio de palabras por artículo: {avg_words:.0f}

Este documento contiene {len(articles)} secciones principales que abarcan 
un total de {total_words} palabras sobre {doc_metadata.get('description', 'el tema correspondiente')}.
"""
    
    def merge_chunks_for_embedding(
        self, 
        chunks: List[DocumentChunk],
        max_tokens: int = 8000
    ) -> List[List[DocumentChunk]]:
        """
        Agrupa chunks para embedding por lotes.
        
        Args:
            chunks: Lista de chunks
            max_tokens: Máximo de tokens por lote
            
        Returns:
            Lista de lotes de chunks
        """
        batches = []
        current_batch = []
        current_tokens = 0
        
        for chunk in chunks:
            chunk_tokens = chunk.word_count  # Aproximación
            
            if current_tokens + chunk_tokens > max_tokens and current_batch:
                batches.append(current_batch)
                current_batch = [chunk]
                current_tokens = chunk_tokens
            else:
                current_batch.append(chunk)
                current_tokens += chunk_tokens
        
        if current_batch:
            batches.append(current_batch)
        
        return batches


# Instancia global
document_chunker = DocumentChunker()
