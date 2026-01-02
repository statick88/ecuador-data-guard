# ============================================================================
# Ecuador Data Guard - Model Selector
# ============================================================================

import os
import httpx
from typing import Optional, Literal, Dict, Any
from enum import Enum
from dataclasses import dataclass


class ModelType(str, Enum):
    """Tipos de modelos disponibles"""
    LLAMA33 = "llama3.3"
    MISTRAL = "mistral"
    MIXTRAL = "mixtral"


class TaskType(str, Enum):
    """Tipos de tareas para selección de modelo"""
    GAP_ANALYSIS = "gap_analysis"
    LEGAL_RESEARCH = "legal_research"
    ARCO_RESPONSE = "arco_response"
    RISK_ASSESSMENT = "risk_assessment"
    RECOMMENDATION = "recommendation"
    NORMALIZATION = "normalization"
    RAG_QUERY = "rag_query"
    GENERAL = "general"


@dataclass
class ModelInfo:
    """Información de un modelo"""
    name: str
    display_name: str
    context_length: int
    strengths: list[str]
    weaknesses: list[str]


@dataclass
class GenerationResult:
    """Resultado de generación"""
    text: str
    model_used: str
    tokens_generated: int
    generation_time: float
    success: bool
    error: Optional[str] = None


class ModelSelector:
    """
    Selector inteligente de modelos según tipo de tarea.
    
    Responsibilities:
    - Verificar modelos disponibles en Ollama
    - Seleccionar modelo óptimo según tarea
    - Generar respuestas con fallback
    - Manejar errores de conexión
    
    Usage:
        selector = ModelSelector()
        
        # Selección automática
        model = selector.select_model(TaskType.GAP_ANALYSIS)
        
        # Generación
        result = await selector.generate(
            prompt="Analiza las brechas de cumplimiento...",
            task_type=TaskType.GAP_ANALYSIS,
            context="..."
        )
    
    Attributes:
        ollama_host: URL del servidor Ollama
        available_models: Modelos disponibles
        task_model_mapping: Mapeo tarea -> modelo
    """
    
    # Información de modelos
    MODELS_INFO = {
        ModelType.LLAMA33: ModelInfo(
            name="llama3.3",
            display_name="Llama 3.3 70B",
            context_length=131072,
            strengths=[
                "Excelente para análisis estructurado",
                "Mejor seguimiento de instrucciones complejas",
                "Mayor precisión en datos estructurados (JSON, tablas)",
                "Mejor comprensión de contexto largo",
                "Respuestas más consistentes"
            ],
            weaknesses=[
                "Puede ser más lento",
                "Mayor consumo de recursos"
            ]
        ),
        ModelType.MISTRAL: ModelInfo(
            name="mistral",
            display_name="Mistral 7B",
            context_length=32768,
            strengths=[
                "Más rápido y eficiente",
                "Menor consumo de recursos",
                "Excelente para generación de ideas",
                "Buen balance calidad-velocidad"
            ],
            weaknesses=[
                "Contexto más limitado",
                "Menos preciso con datos estructurados"
            ]
        ),
    }
    
    # Mapeo tarea -> modelo preferido
    TASK_MODEL_MAPPING = {
        TaskType.GAP_ANALYSIS: ModelType.LLAMA33,
        TaskType.LEGAL_RESEARCH: ModelType.MISTRAL,
        TaskType.ARCO_RESPONSE: ModelType.LLAMA33,
        TaskType.RISK_ASSESSMENT: ModelType.LLAMA33,
        TaskType.RECOMMENDATION: ModelType.MISTRAL,
        TaskType.NORMALIZATION: ModelType.LLAMA33,
        TaskType.RAG_QUERY: ModelType.MISTRAL,
        TaskType.GENERAL: ModelType.LLAMA33,
    }
    
    def __init__(self, ollama_host: Optional[str] = None):
        """
        Inicializa el ModelSelector.
        
        Args:
            ollama_host: URL del servidor Ollama (default: OLLAMA_HOST env var)
        """
        self.ollama_host = ollama_host or os.getenv("OLLAMA_HOST", "http://localhost:11434")
        self.available_models: list[str] = []
        self._check_available_models()
    
    def _check_available_models(self) -> list[str]:
        """
        Verifica qué modelos están disponibles en Ollama.
        
        Returns:
            Lista de nombres de modelos disponibles
        """
        try:
            with httpx.Client(timeout=10.0) as client:
                response = client.get(f"{self.ollama_host}/api/tags")
                
                if response.status_code == 200:
                    data = response.json()
                    self.available_models = [
                        m['name'].split(':')[0] 
                        for m in data.get('models', [])
                    ]
                    print(f"✅ Modelos disponibles: {self.available_models}")
                else:
                    print(f"⚠️ Error verificando modelos: HTTP {response.status_code}")
                    self.available_models = []
        except Exception as e:
            print(f"⚠️ Error conectando a Ollama: {e}")
            self.available_models = []
        
        return self.available_models
    
    def is_model_available(self, model: ModelType) -> bool:
        """Verifica si un modelo específico está disponible."""
        return model.value in self.available_models
    
    def get_available_models_info(self) -> Dict[str, ModelInfo]:
        """Obtiene información de los modelos disponibles."""
        return {
            name: info 
            for name, info in self.MODELS_INFO.items()
            if self.is_model_available(name)
        }
    
    def select_model(self, 
                    task_type: TaskType,
                    force_model: Optional[ModelType] = None,
                    fallback: bool = True) -> ModelType:
        """
        Selecciona el modelo más apropiado para una tarea.
        
        Args:
            task_type: Tipo de tarea a realizar
            force_model: Forzar un modelo específico (para testing)
            fallback: Si True, usa modelo alternativo si el preferido no está
            
        Returns:
            Modelo seleccionado
            
        Raises:
            ValueError: Si ningún modelo está disponible
        """
        # Si se fuerza un modelo
        if force_model and self.is_model_available(force_model):
            return force_model
        
        # Obtener modelo preferido
        preferred = self.TASK_MODEL_MAPPING.get(task_type, ModelType.LLAMA33)
        
        # Verificar disponibilidad
        if self.is_model_available(preferred):
            return preferred
        
        # Fallback a otro modelo
        if not fallback:
            raise ValueError(
                f"Modelo preferido {preferred.value} no disponible y fallback desactivado"
            )
        
        # Intentar fallback
        for model_type in ModelType:
            if model_type != preferred and self.is_model_available(model_type):
                print(f"⚠️ {preferred.value} no disponible, usando {model_type.value}")
                return model_type
        
        # Si ningún modelo está disponible
        raise ValueError(
            f"No hay modelos disponibles. Instala al menos uno: "
            f"{[m.value for m in ModelType]}"
        )
    
    async def generate(self, 
                      prompt: str,
                      task_type: TaskType = TaskType.GENERAL,
                      context: Optional[str] = None,
                      temperature: float = 0.7,
                      max_tokens: int = 2000,
                      stream: bool = False,
                      system_prompt: Optional[str] = None) -> GenerationResult:
        """
        Genera respuesta usando el modelo seleccionado automáticamente.
        
        Args:
            prompt: Prompt principal
            task_type: Tipo de tarea
            context: Contexto adicional (para RAG)
            temperature: Creatividad del modelo (0.0 - 1.0)
            max_tokens: Máximo de tokens a generar
            stream: Si True, retorna stream de tokens
            system_prompt: Prompt del sistema
            
        Returns:
            GenerationResult con la respuesta
        """
        import time
        start_time = time.time()
        
        try:
            # Seleccionar modelo
            model = self.select_model(task_type)
            
            # Construir prompt completo
            full_prompt = self._build_prompt(prompt, context, system_prompt)
            
            # Generar request
            payload = {
                "model": model.value,
                "prompt": full_prompt,
                "stream": stream,
                "options": {
                    "temperature": max(0.0, min(1.0, temperature)),
                    "num_predict": min(max_tokens, 4096),
                    "top_p": 0.9,
                    "top_k": 40,
                }
            }
            
            # Hacer request a Ollama
            async with httpx.AsyncClient(timeout=120.0) as client:
                response = await client.post(
                    f"{self.ollama_host}/api/generate",
                    json=payload
                )
                
                if response.status_code != 200:
                    return GenerationResult(
                        text="",
                        model_used=model.value,
                        tokens_generated=0,
                        generation_time=time.time() - start_time,
                        success=False,
                        error=f"Ollama HTTP {response.status_code}: {response.text}"
                    )
                
                data = response.json()
                
                return GenerationResult(
                    text=data.get('response', ''),
                    model_used=model.value,
                    tokens_generated=data.get('eval_count', 0),
                    generation_time=time.time() - start_time,
                    success=True
                )
                
        except ValueError as e:
            return GenerationResult(
                text="",
                model_used="none",
                tokens_generated=0,
                generation_time=time.time() - start_time,
                success=False,
                error=str(e)
            )
        except Exception as e:
            return GenerationResult(
                text="",
                model_used="",
                tokens_generated=0,
                generation_time=time.time() - start_time,
                success=False,
                error=str(e)
            )
    
    async def generate_rag(self,
                          query: str,
                          context: str,
                          task_type: TaskType = TaskType.RAG_QUERY,
                          **kwargs) -> GenerationResult:
        """
        Genera respuesta para consulta RAG.
        
        Args:
            query: Consulta del usuario
            context: Contexto del documento (RAG)
            task_type: Tipo de tarea
            
        Returns:
            GenerationResult
        """
        rag_prompt = f"""Usa el siguiente contexto para responder la consulta.

Contexto:
{context}

---
Consulta: {query}

Responde basándote únicamente en el contexto proporcionado. 
Si no tienes suficiente información, indícalo claramente.
"""
        
        return await self.generate(
            prompt=rag_prompt,
            task_type=task_type,
            **kwargs
        )
    
    def _build_prompt(self, 
                     prompt: str, 
                     context: Optional[str],
                     system_prompt: Optional[str]) -> str:
        """Construye el prompt completo."""
        if system_prompt:
            full_prompt = f"{system_prompt}\n\n{prompt}"
        else:
            full_prompt = prompt
        
        if context:
            full_prompt = f"Contexto relevante:\n{context}\n\n---\n\n{prompt}"
        
        return full_prompt
    
    def get_fallback_model(self, current_model: ModelType) -> Optional[ModelType]:
        """Obtiene modelo alternativo para fallback."""
        available = [m for m in ModelType if self.is_model_available(m)]
        
        if current_model in available and len(available) > 1:
            available.remove(current_model)
            return available[0]
        
        return available[0] if available else None
    
    def health_check(self) -> Dict[str, Any]:
        """Verifica el estado de la conexión con Ollama."""
        status = {
            "ollama_host": self.ollama_host,
            "connected": False,
            "models_available": [],
            "latency_ms": None,
        }
        
        try:
            start = time.time()
            with httpx.Client(timeout=5.0) as client:
                response = client.get(f"{self.ollama_host}/api/tags")
                latency = (time.time() - start) * 1000
                
                status["connected"] = response.status_code == 200
                status["latency_ms"] = round(latency, 2)
                
                if response.status_code == 200:
                    data = response.json()
                    status["models_available"] = [
                        m['name'] for m in data.get('models', [])
                    ]
        except Exception as e:
            status["error"] = str(e)
        
        return status


# Instancia global del ModelSelector
model_selector = ModelSelector()
