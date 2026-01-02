# 🤖 AGENTES - Ecuador Data Guard

**Proyecto:** Sistema de cumplimiento LOPDP Ecuador  
**Arquitectura:** Gentleman Architecture  
**Última actualización:** 2025-01-02

---

## 📖 Principios de Gentleman Architecture

### 1. **Código Limpio y Legible (Clean Code)**
> *"El código se escribe una vez, pero se lee miles de veces."*

**Reglas:**
- ✅ Nombres descriptivos que revelan intención
- ✅ Funciones pequeñas (máximo 20-30 líneas)
- ✅ Un nivel de abstracción por función
- ✅ Sin duplicación (DRY - Don't Repeat Yourself)
- ✅ Comentarios solo para explicar "POR QUÉ", no "QUÉ"

**Ejemplo:**
```python
# ❌ MAL
def proc(d):
    return [x for x in d if x['a'] > 10]

# ✅ BIEN
def filter_active_obligations(obligations: list[dict]) -> list[dict]:
    """
    Filtra obligaciones con riesgo alto (mayor a 10%)
    
    Args:
        obligations: Lista de obligaciones con nivel de riesgo
        
    Returns:
        Lista filtrada de obligaciones activas
    """
    return [obs for obs in obligations if obs['risk_level'] > 0.10]
```

---

### 2. **Principios SOLID**
> *"Cada módulo debe tener una única razón para cambiar."*

#### **S - Single Responsibility Principle**
```python
# ❌ MAL: La clase hace todo
class GapAnalyzer:
    def analyze(self):
        # Calcula brechas
        pass
    def generate_pdf(self):
        # Genera PDF
        pass
    def send_email(self):
        # Envía email
        pass

# ✅ BIEN: Responsabilidades separadas
class GapAnalyzer:
    def analyze(self) -> GapAnalysisResult:
        """Solo analiza brechas"""
        pass

class PDFReportGenerator:
    def generate(self, result: GapAnalysisResult) -> bytes:
        """Solo genera PDF"""
        pass

class EmailService:
    def send(self, to: str, content: str) -> bool:
        """Solo envía emails"""
        pass
```

#### **O - Open/Closed Principle**
```python
# ✅ BIEN: Abierto para extensión, cerrado para modificación
class RiskCalculator(ABC):
    @abstractmethod
    def calculate(self, obligations: list[Obligation]) -> float:
        pass

class SPDPRiskCalculator(RiskCalculator):
    """Calculadora según metodología SPDP"""
    def calculate(self, obligations: list[Obligation]) -> float:
        # Implementación específica SPDP
        pass

class GDPRRiskCalculator(RiskCalculator):
    """Calculadora según metodología GDPR (futuro)"""
    def calculate(self, obligations: list[Obligation]) -> float:
        # Implementación específica GDPR
        pass
```

#### **L - Liskov Substitution Principle**
#### **I - Interface Segregation Principle**
#### **D - Dependency Inversion Principle**

---

### 3. **Domain-Driven Design (DDD)**
> *"El código debe reflejar el lenguaje del dominio."*

**Estrategia Ubiquitosa del Proyecto:**
- **Empresa**: Organización que debe cumplir la LOPDP
- **Delegado de Protección de Datos (DPD)**: Auditor/asesor certificado
- **Obligación LOPDP**: Requisito legal a cumplir
- **Diagnóstico de Brechas**: Análisis de cumplimiento
- **Solicitud ARCO-PAL**: Derechos de los titulares
- **Registro de Actividades de Tratamiento (RAT)**: Inventario de tratamientos
- **Matriz de Riesgos**: Evaluación según metodología SPDP
- **Multa**: Sanción hasta 1% del volumen de negocio
- **Plazo Crítico**: 31 de diciembre de 2025 (registro DPD)

**Estructura por Capas:**
```
backend/
├── domain/              # Dominio puro (sin dependencias externas)
│   ├── entities/        # Entidades de negocio
│   ├── value_objects/   # Objetos de valor
│   └── services/        # Servicios de dominio
├── application/        # Casos de uso
│   ├── use_cases/       # Orquestadores
│   └── dto/            # Data Transfer Objects
├── infrastructure/      # Implementaciones técnicas
│   ├── repositories/    # Persistencia
│   ├── external/        # APIs externas (Ollama, SMTP)
│   └── persistence/     # DB, ChromaDB
└── presentation/        # API, Webhooks
```

---

### 4. **Testing-First (TDD)**
> *"Si no tienes pruebas, no tienes código, solo sugerencias."*

**Pirámide de Testing:**
```
           /\
          /E2E\        10% - Pruebas end-to-end críticas
         /------\
        /Integration\  20% - Pruebas de integración
       /------------\
      /   Unit Tests  \   70% - Pruebas unitarias
     /----------------\
```

**Convenciones de Testing:**
```python
# backend/tests/test_gap_analysis.py

class TestGapAnalyzer:
    """Tests para GapAnalyzer"""
    
    def test_should_calculate_compliance_score_correctly(self):
        """Debe calcular el score de cumplimiento correctamente"""
        # Arrange
        analyzer = GapAnalyzer()
        obligations = [
            self._create_obligation(fulfilled=True),
            self._create_obligation(fulfilled=True),
            self._create_obligation(fulfilled=False),
        ]
        
        # Act
        result = analyzer.calculate_compliance(obligations)
        
        # Assert
        assert result.score == 66.66666666666666
        assert result.total_obligations == 3
        assert result.fulfilled_obligations == 2
    
    def test_should_detect_critical_obligations_not_fulfilled(self):
        """Debe detectar obligaciones críticas no cumplidas"""
        # Arrange
        analyzer = GapAnalyzer()
        obligations = [
            self._create_obligation(fulfilled=False, risk=0.95),  # DPD no registrado
        ]
        
        # Act
        result = analyzer.analyze(obligations)
        
        # Assert
        assert len(result.critical_gaps) == 1
        assert result.critical_gaps[0]['obligation_id'] == 'DPD_REGISTRADO'
```

**Cobertura mínima requerida:**
- ✅ Unit tests: 80%+ cobertura
- ✅ Integration tests: 60%+ cobertura
- ✅ E2E tests: Flujos críticos (login, diagnóstico, reporte)

---

### 5. **Documentación Viva (Living Documentation)**
> *"La documentación que no se mantiene, es peor que no tener documentación."*

**Principios:**
1. **Código como documentación**: Nombres descriptivos
2. **Tests como documentación**: Tests explican comportamiento
3. **Markdown actualizado**: README, AGENTES.md, API docs
4. **Diagrams como código**: Mermaid en markdown
5. **Changelogs**: Semántico (MAJOR.MINOR.PATCH)

**Ejemplo de Diagrama en Código:**
```mermaid
graph TD
    A[Usuario] --> B[FastAPI API]
    B --> C{Rate Limit}
    C -->|Permitido| D[Auth Handler]
    C -->|Bloqueado| E[HTTP 429]
    D --> F[Gap Analyzer Service]
    F --> G[Prompt Shield]
    G --> H[Ollama LLM]
    H --> I[RAG Engine]
    I --> J[ChromaDB]
    J --> K[Response]
    K --> L[Report Generator]
    L --> M[Email Service]
    M --> N[Usuario]
```

---

### 6. **Separación de Responsabilidades (Hexagonal Architecture)**
> *"La lógica de negocio no debe depender de la tecnología."*

**Ports & Adapters:**

```python
# domain/ports/obligation_repository.py (Port)
from abc import ABC, abstractmethod

class ObligationRepository(ABC):
    """Interfaz para repositorio de obligaciones"""
    
    @abstractmethod
    def find_by_company(self, company_id: int) -> list[Obligation]:
        pass
    
    @abstractmethod
    def save(self, obligation: Obligation) -> None:
        pass

# infrastructure/adapters/sql_obligation_repository.py (Adapter)
class SQLObligationRepository(ObligationRepository):
    """Implementación con SQLAlchemy"""
    
    def __init__(self, session: Session):
        self.session = session
    
    def find_by_company(self, company_id: int) -> list[Obligation]:
        return self.session.query(Obligation).filter(
            Obligation.company_id == company_id
        ).all()
```

---

### 7. **Git Flow y Convenciones**
> *"Un buen historial de Git cuenta la historia del proyecto."*

**Branch Model:**
```
main (producción)
  ↑
develop (integración)
  ↑
feature/dpd-validation
feature/gap-analysis-improvements
bugfix/rate-limit-error
```

**Convenciones de Commits:**
```
feat: agregar módulo de validación de certificados DPD
fix: corregir cálculo de multas para empresas grandes
docs: actualizar AGENTES.md con nuevas reglas
test: agregar tests unitarios para GapAnalyzer
refactor: simplificar lógica de RateLimiter
chore: actualizar dependencias a últimas versiones
```

**Pull Request Template:**
```markdown
## Descripción
Breve descripción del cambio

## Tipo de cambio
- [ ] Feature
- [ ] Bugfix
- [ ] Refactor
- [ ] Docs
- [ ] Tests

## Checklist
- [ ] Tests agregados/pasando
- [ ] Documentación actualizada
- [ ] Código sigue estilo del proyecto
- [ ] Sin advertencias de linting

## Testing
Instrucciones de cómo probar este cambio

## Screenshots
Si aplica UI changes
```

---

### 8. **Error Handling y Logging**
> *"Un buen error es un error que te ayuda a solucionarlo."*

**Principios de Error Handling:**

```python
# domain/exceptions.py
class DomainException(Exception):
    """Base exception para dominio"""
    pass

class ObligationNotFoundException(DomainException):
    """Obligación no encontrada"""
    pass

class ValidationException(DomainException):
    """Error de validación"""
    pass

# application/use_cases/gap_analysis.py
try:
    result = analyzer.analyze(company_id)
except ObligationNotFoundException as e:
    logger.warning(f"Obligación no encontrada: {e}")
    raise HTTPException(status_code=404, detail=str(e))
except ValidationException as e:
    logger.error(f"Error de validación: {e}")
    raise HTTPException(status_code=400, detail=str(e))
except Exception as e:
    logger.critical(f"Error inesperado en análisis: {e}", exc_info=True)
    raise HTTPException(status_code=500, detail="Error interno del servidor")
```

**Logging Strategy:**
```python
import structlog

logger = structlog.get_logger()

# En servicio de negocio
logger.info("gap_analysis_started", 
           company_id=company.id, 
           user_id=user.id)

# En caso de error
logger.error("gap_analysis_failed",
             company_id=company.id,
             error=str(e),
             traceback=traceback.format_exc())
```

---

### 9. **Security First**
> *"La seguridad no es un feature, es un requisito."*

**Checklist de Seguridad:**

- ✅ **Input Validation**: Validar todos los inputs
- ✅ **Output Encoding**: Sanitizar outputs
- ✅ **Authentication**: JWT con expiración
- ✅ **Authorization**: Verificar permisos por rol
- ✅ **Rate Limiting**: Prevenir abuso
- ✅ **SQL Injection**: Usar ORMs (SQLAlchemy)
- ✅ **XSS Protection**: Headers de seguridad
- ✅ **CORS**: Restringir orígenes permitidos
- ✅ **PII Protection**: PromptShield para LLM
- ✅ **File Upload**: Validar tipo y tamaño
- ✅ **Secrets Management**: Variables de entorno
- ✅ HTTPS**: En producción

**Ejemplo de Validación de Input:**
```python
from pydantic import BaseModel, validator, Field

class CreateCompanyRequest(BaseModel):
    nombre: str = Field(..., min_length=1, max_length=255)
    ruc: str = Field(..., regex=r'^\d{13}$')  # RUC ecuatoriano
    email: EmailStr
    volumen_negocio: float = Field(..., ge=0)
    
    @validator('ruc')
    def validate_ruc_checksum(cls, v):
        """Validar dígito verificador RUC"""
        if not cls._ruc_checksum_valid(v):
            raise ValueError('RUC inválido: dígito verificador incorrecto')
        return v
    
    @staticmethod
    def _ruc_checksum_valid(ruc: str) -> bool:
        """Algoritmo de validación RUC Ecuador"""
        # Implementación del algoritmo
        pass
```

---

### 10. **Performance y Escalabilidad**
> *"El código que funciona hoy, debe funcionar mañana con 10x más usuarios."*

**Principios:**

```python
# ✅ BIEN: Paginación para listas grandes
async def list_obligations(
    company_id: int,
    page: int = 1,
    per_page: int = 20
) -> PaginatedResult[Obligation]:
    offset = (page - 1) * per_page
    query = (
        session.query(Obligation)
        .filter(Obligation.company_id == company_id)
        .limit(per_page)
        .offset(offset)
    )
    total = query.count()
    items = query.all()
    
    return PaginatedResult(
        items=items,
        total=total,
        page=page,
        per_page=per_page
    )

# ✅ BIEN: Caching para operaciones costosas
from functools import lru_cache

@lru_cache(maxsize=128)
def get_obligation(obligation_id: str) -> Obligation:
    """Cachea obligaciones frecuentes"""
    return db.query(Obligation).get(obligation_id)

# ✅ BIEN: Async para I/O operations
async def generate_report_pdf(analysis_id: int) -> str:
    """Generación asíncrona de PDF"""
    # Genera PDF sin bloquear el servidor
    report_url = await pdf_service.generate_async(analysis_id)
    return report_url
```

---

## 🎯 Agentes del Proyecto

### **Agente 1: Ingesta de Normativa**
**Responsabilidad:** Descargar, procesar e indexar documentos de la SPDP

```python
class NormativeIngestionAgent:
    """
    Agente de ingesta de normativa legal
    
    Responsabilidades:
    - Descargar PDFs de la SPDP
    - Procesar documentos (PDF -> Texto)
    - Chunk inteligente (por artículos)
    - Generar embeddings
    - Indexar en ChromaDB
    
    No hace:
    - No procesa emails de usuarios
    - No genera reportes
    - No interactúa con frontend
    """
    
    async def ingest_new_document(self, url: str) -> None:
        """Ingesta un nuevo documento normativo"""
        doc = await self.downloader.fetch(url)
        text = await self.processor.extract_text(doc)
        chunks = self.chunker.chunk_by_articles(text)
        await self.vector_store.index(chunks)
```

---

### **Agente 2: Análisis de Brechas**
**Responsabilidad:** Evaluar cumplimiento de la LOPDP

```python
class GapAnalysisAgent:
    """
    Agente de diagnóstico de brechas
    
    Responsabilidades:
    - Evaluar obligaciones LOPDP
    - Calcular score de cumplimiento
    - Generar matriz de riesgos SPDP
    - Calcular multas potenciales
    - Generar recomendaciones con IA
    
    No hace:
    - No envía emails
    - No genera PDFs
    - No gestiona usuarios
    """
    
    async def analyze_company(self, company: Company) -> GapAnalysisResult:
        """Realiza diagnóstico completo de la empresa"""
        obligations = self.obligation_repo.find_by_company(company.id)
        gap_result = self.evaluator.evaluate(obligations)
        risk_matrix = self.risk_calculator.generate(gap_result)
        fines = self.fine_calculator.calculate(gap_result, company.volumen_negocio)
        recommendations = await self.ai_generator.generate(gap_result)
        
        return GapAnalysisResult(
            gap_result=gap_result,
            risk_matrix=risk_matrix,
            fines=fines,
            recommendations=recommendations
        )
```

---

### **Agente 3: Respuesta ARCO**
**Responsabilidad:** Gestionar solicitudes de derechos ARCO-PAL

```python
class ARCOResponseAgent:
    """
    Agente de respuesta a solicitudes ARCO-PAL
    
    Responsabilidades:
    - Registrar solicitud ARCO
    - Validar identidad del solicitante
    - Generar respuesta con IA
    - Cumplir plazo de 15 días
    - Notificar al solicitante
    
    No hace:
    - No procesa solicitudes no-ARCO
    - No gestiona otros tipos de notificaciones
    """
    
    async def handle_request(self, request: ARCORequest) -> ARCOResponse:
        """Procesa solicitud ARCO"""
        self.validator.verify_request(request)
        data = self.data_retriever.retrieve(request.solicitante_id)
        response = await self.ai_generator.generate_response(request, data)
        self.notifier.notify_solicitante(request, response)
        
        return ARCOResponse(
            request_id=request.id,
            response=response,
            deadline_met=True
        )
```

---

### **Agente 4: Generación de RAT**
**Responsabilidad:** Generar Registros de Actividades de Tratamiento

```python
class RATGeneratorAgent:
    """
    Agente de generación de RAT
    
    Responsabilidades:
    - Crear nuevos registros RAT
    - Actualizar existentes
    - Validar campos obligatorios
    - Generar PDF del RAT
    - Notificar cambios relevantes
    
    No hace:
    - No gestiona usuarios
    - No procesa normativas
    """
    
    async def create_rat_entry(self, data: RATData) -> RATRegistry:
        """Crea un nuevo registro RAT"""
        self.validator.validate(data)
        rat = RATRegistry(**data.dict())
        self.repo.save(rat)
        
        if rat.requiere_evaluacion_impacto:
            await self.notification_service.notify_dpd(
                company_id=rat.company_id,
                type="evaluacion_impacto_requerida"
            )
        
        return rat
```

---

### **Agente 5: Notificaciones**
**Responsabilidad:** Enviar alertas y recordatorios

```python
class NotificationAgent:
    """
    Agente de notificaciones
    
    Responsabilidades:
    - Enviar emails de recordatorio
    - Notificar plazos críticos
    - Alertar sobre solicitudes pendientes
    - Gestionar preferencias de usuario
    
    No hace:
    - No genera contenido (usa templates)
    - No procesa lógica de negocio
    """
    
    async def send_dpd_reminder(self, company: Company) -> bool:
        """Envía recordatorio de registro DPD"""
        if company.tiene_dpd:
            return False
        
        days_remaining = self._calculate_days_remaining()
        if days_remaining <= 30:
            users = self.user_repo.find_by_company(company.id, role="empresa_admin")
            for user in users:
                await self.email_service.send_dpd_reminder(
                    user=user,
                    company=company,
                    days_remaining=days_remaining
                )
            return True
        
        return False
```

---

### **Agente 6: Validación de Certificados DPD**
**Responsabilidad:** Validar certificados de DPDs

```python
class DPDValidationAgent:
    """
    Agente de validación de certificados DPD
    
    Responsabilidades:
    - Subir certificado a sistema
    - Validar formato y tamaño
    - Verificar contra SPDP
    - Actualizar estado de usuario
    - Notificar resultado
    
    No hace:
    - No crea usuarios
    - No asigna roles
    """
    
    async def validate_certificate(
        self, 
        user: User, 
        certificate: DPDCertificate
    ) -> ValidationResponse:
        """Valida certificado DPD"""
        self.validator.validate_file(certificate.file)
        self.validator.validate_registration_number(certificate.numero_registro)
        
        spdp_valid = await self.spdp_client.verify(certificate.numero_registro)
        
        if spdp_valid:
            user.es_dpd_certificado = True
            user.dpd_registro_spdp = certificate.numero_registro
            certificate.estado = DPDValidationStatus.APPROVED
        else:
            certificate.estado = DPDValidationStatus.REJECTED
        
        await self.email_service.send_validation_result(
            user=user,
            result=spdp_valid
        )
        
        return ValidationResponse(
            certificate_id=certificate.id,
            valid=spdp_valid
        )
```

---

### **Agente 7: Rate Limiting**
**Responsabilidad:** Controlar uso por usuario/rol

```python
class RateLimitingAgent:
    """
    Agente de control de uso
    
    Responsabilidades:
    - Limitar requests por minuto
    - Controlar uso mensual por plan
    - Prevenir abuso
    - Notificar límites alcanzados
    
    No hace:
    - No decide qué es "abuso" (usa configuración)
    - No bloquea usuarios directamente (lanza excepciones)
    """
    
    async def check_limit(
        self, 
        user: User, 
        endpoint_type: str
    ) -> RateLimitCheck:
        """Verifica si usuario excedió límite"""
        limits = self.rate_limit_repo.find_by_company(user.company_id)
        
        current_usage = self._get_current_usage(user.company_id, endpoint_type)
        limit = self._get_limit(limits, endpoint_type, user.role)
        
        if current_usage >= limit:
            await self.notification_service.notify_limit_reached(
                user=user,
                endpoint_type=endpoint_type
            )
            
            return RateLimitCheck(
                allowed=False,
                remaining=0,
                reset_at=self._calculate_reset_time()
            )
        
        return RateLimitCheck(
            allowed=True,
            remaining=limit - current_usage,
            reset_at=self._calculate_reset_time()
        )
```

---

## 📊 Matriz de Responsabilidades

| Agente | Ingesta Normativa | Análisis Brechas | ARCO | RAT | Notificaciones | DPD Cert | Rate Limit |
|--------|------------------|------------------|------|-----|----------------|----------|------------|
| **Ingesta Normativa** | ✅ | | | | | | |
| **Análisis Brechas** | | ✅ | | | | | |
| **ARCO Response** | | | ✅ | | | | |
| **RAT Generator** | | | | ✅ | | | |
| **Notifications** | | | | | ✅ | | |
| **DPD Validation** | | | | | | ✅ | |
| **Rate Limiting** | | | | | | | ✅ |

---

## 🎓 Reglas de Oro para los Agentes

1. **Un Agente = Una Responsabilidad Principal**
   - Cada agente tiene un propósito claro y único
   - Evitar agentes "God Class" que hacen todo

2. **Independencia Tecnológica**
   - La lógica de negocio no depende del framework
   - Puedes cambiar DB, API, etc., sin tocar el dominio

3. **Tests como Especificación**
   - Los tests definen qué hace el agente
   - Si cambias el comportamiento, cambia el test primero

4. **Logging Observabilidad**
   - Cada agente logga sus acciones
   - Usa structured logging (JSON)

5. **Error Boundaries**
   - Los errores se manejan en los bordes
   - El dominio lanza excepciones específicas

6. **Sin Efectos Secundarios Ocultos**
   - Todo está declarado en la firma
   - No mutar parámetros de entrada

7. **Inmutabilidad donde sea posible**
   - Preferir objetos inmutables
   - Facilita testing y paralelismo

---

## 🔄 Flujo de Trabajo con Agentes

```mermaid
sequenceDiagram
    participant User
    participant API
    participant GapAnalysisAgent
    participant ARCOAgent
    participant RATAgent
    participant NotificationAgent
    participant DPDValidationAgent
    
    User->>API: Crear diagnóstico
    API->>GapAnalysisAgent: analyze_company()
    GapAnalysisAgent->>GapAnalysisAgent: evaluar_obligaciones()
    GapAnalysisAgent->>GapAnalysisAgent: calcular_riesgos()
    GapAnalysisAgent->>GapAnalysisAgent: generar_recomendaciones()
    GapAnalysisAgent-->>API: GapAnalysisResult
    API-->>User: Resultado + PDF URL
    
    par Recordatorios
        GapAnalysisAgent->>NotificationAgent: send_completion_email()
        NotificationAgent-->>User: Email con resultados
    end
    
    User->>API: Subir certificado DPD
    API->>DPDValidationAgent: validate_certificate()
    DPDValidationAgent->>DPDValidationAgent: verificar_con_SPDP()
    DPDValidationAgent->>NotificationAgent: notify_validation_result()
    NotificationAgent-->>User: Email con resultado
```

---

## 📚 Referencias

- **Clean Code** - Robert C. Martin
- **Clean Architecture** - Robert C. Martin
- **Domain-Driven Design** - Eric Evans
- **Gentleman Architecture** - Autor Original
- **Test-Driven Development** - Kent Beck
- **Working Effectively with Legacy Code** - Michael Feathers

---

**¡Estos agentes son los caballeros de tu proyecto! Trátalos con respeto, y tu código será elegante y mantenible.** 🎩
