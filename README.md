# 🇪🇨 Ecuador Data Guard

> Sistema de inteligencia artificial para cumplimiento de la Ley Orgánica de Protección de Datos Personales (LOPDP) de Ecuador

[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.109+-green.svg)](https://fastapi.tiangolo.com/)
[![Next.js](https://img.shields.io/badge/Next.js-14+-black.svg)](https://nextjs.org/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16+-blue.svg)](https://www.postgresql.org/)
[![TypeScript](https://img.shields.io/badge/TypeScript-5-blue.svg)](https://www.typescriptlang.org/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Tests](https://img.shields.io/badge/Tests-200+-green.svg)]()

---

## 📋 Índice

- [🎯 Visión del Proyecto](#-visión-del-proyecto)
- [🏗️ Arquitectura](#-arquitectura)
- [🚀 Stack Tecnológico](#-stack-tecnológico)
- [📊 Progreso del Proyecto](#-progreso-del-proyecto)
- [📖 Documentación](#-documentación)
- [🛠️ Configuración Inicial](#️-configuración-inicial)
- [🤝 Contribución](#-contribución)
- [📄 Licencia](#-licencia)

---

## 🎯 Visión del Proyecto

**Ecuador Data Guard** es una plataforma de IA local (On-Premise) que ayuda a las empresas en Ecuador a cumplir con la LOPDP mediante:

- 📊 **Diagnóstico de Brechas**: Análisis automatizado de cumplimiento con recomendaciones IA
- 📝 **Gestión ARCO-PAL**: Respuestas a solicitudes de derechos en 15 días
- 📋 **Registros RAT**: Generación automática de Registros de Actividades de Tratamiento
- ⚠️ **Alertas de Plazos**: Recordatorios automáticos (ej. 31/12/2025 para registro DPD)
- 💰 **Cálculo de Multas**: Estimación de sanciones (hasta 1% volumen de negocio)
- 🔒 **Privacidad desde el Diseño**: Módulo PromptShield para protección de PII

---

## 🏗️ Arquitectura

### Arquitectura Hexagonal (Gentleman Architecture)

```
┌─────────────────────────────────────────────────────────────┐
│                     PRESENTATION                             │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │
│  │   Next.js    │  │  FastAPI API │  │  Email SMTP  │     │
│  │   Frontend   │  │  Backend     │  │  Service     │     │
│  └──────────────┘  └──────────────┘  └──────────────┘     │
└───────────────────────────┬─────────────────────────────────┘
                            │
┌───────────────────────────▼─────────────────────────────────┐
│                    APPLICATION                              │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │
│  │ Gap Analysis │  │  ARCO-PAL    │  │     RAT      │     │
│  │   Use Cases  │  │  Use Cases   │  │   Use Cases  │     │
│  └──────────────┘  └──────────────┘  └──────────────┘     │
└───────────────────────────┬─────────────────────────────────┘
                            │
┌───────────────────────────▼─────────────────────────────────┐
│                      DOMAIN                                  │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │
│  │   Entities   │  │ Value Objects│  │   Services   │     │
│  │  (Company,   │  │  (Obligation,│  │  (Domain     │     │
│  │   User, RAT) │  │   RiskMatrix) │  │   Logic)     │     │
│  └──────────────┘  └──────────────┘  └──────────────┘     │
└───────────────────────────┬─────────────────────────────────┘
                            │
┌───────────────────────────▼─────────────────────────────────┐
│                  INFRASTRUCTURE                             │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │
│  │ PostgreSQL   │  │   ChromaDB   │  │    Ollama    │     │
│  │   Database   │  │ Vector Store │  │  (LLaMA 3.3, │     │
│  │              │  │              │  │   Mistral)   │     │
│  └──────────────┘  └──────────────┘  └──────────────┘     │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │
│  │  Redis       │  │   File       │  │   External   │     │
│  │  (Rate Limit)│  │  Storage     │  │   APIs       │     │
│  └──────────────┘  └──────────────┘  └──────────────┘     │
└─────────────────────────────────────────────────────────────┘
```

### Agentes del Sistema

| Agente | Responsabilidad | Estado |
|--------|----------------|--------|
| **NormativeIngestionAgent** | Descargar e indexar normativa SPDP | ⏳ Pendiente |
| **GapAnalysisAgent** | Diagnosticar brechas LOPDP | ⏳ Pendiente |
| **ARCOResponseAgent** | Gestionar solicitudes ARCO-PAL | ⏳ Pendiente |
| **RATGeneratorAgent** | Generar registros RAT | ⏳ Pendiente |
| **NotificationAgent** | Enviar alertas y recordatorios | ⏳ Pendiente |
| **DPDValidationAgent** | Validar certificados DPD | ⏳ Pendiente |
| **RateLimitingAgent** | Controlar uso por rol | ⏳ Pendiente |

📖 **Ver más**: [docs/arquitectura.md](docs/arquitectura.md)

---

## 🚀 Stack Tecnológico

### Backend (FastAPI)
```
┌─────────────────────────────────────────┐
│           FASTAPI STACK                │
├─────────────────────────────────────────┤
│ Framework:     FastAPI 0.109+           │
│ Database:      PostgreSQL 16 (SQLAlchemy)│
│ ORM:           SQLAlchemy 2.0+           │
│ Migrations:    Alembic                   │
│ Auth:          JWT (python-jose)        │
│ Validation:    Pydantic 2.5+             │
│ Vector DB:     ChromaDB                  │
│ LLM:           Ollama (Llama 3.3/Mistral) │
│ RAG Framework: LangChain / LlamaIndex    │
│ PDF Gen:       ReportLab                 │
│ Email:         SMTP + Jinja2 templates   │
│ Rate Limit:    Custom + Redis (opcional)│
│ Logging:       Structlog                 │
│ Testing:       pytest + pytest-asyncio   │
└─────────────────────────────────────────┘
```

### Frontend (Next.js 14+)
```
┌─────────────────────────────────────────┐
│           NEXT.JS STACK                │
├─────────────────────────────────────────┤
│ Framework:     Next.js 14 (App Router)  │
│ Language:      TypeScript 5+             │
│ Styling:       Tailwind CSS              │
│ UI Library:    shadcn/ui                │
│ State Mgmt:    Zustand                   │
│ Forms:         React Hook Form + Zod     │
│ HTTP Client:   Axios / Fetch             │
│ Charts:        Recharts / MUI X Charts   │
│ Icons:         Lucide React              │
│ Date Utils:    date-fns                  │
│ PDF View:      react-pdf                 │
└─────────────────────────────────────────┘
```

### DevOps
```
┌─────────────────────────────────────────┐
│            DEVOPS STACK                │
├─────────────────────────────────────────┤
│ Container:     Docker Compose            │
│ Orchestration: Docker Swarm (opcional)  │
│ CI/CD:         GitHub Actions            │
│ Monitoring:    Prometheus + Grafana     │
│ Logs:          Loki (opcional)           │
│ Reverse Proxy: Nginx                    │
│ SSL:           Let's Encrypt / Certbot  │
│ Backup:        pg_dump + S3/Glacier     │
└─────────────────────────────────────────┘
```

📖 **Ver arquitectura completa**: [docs/arquitectura.md](docs/arquitectura.md)

### Backend (FastAPI)
```
┌─────────────────────────────────────────┐
│           FASTAPI STACK                │
├─────────────────────────────────────────┤
│ Framework:     FastAPI 0.109+           │
│ Database:      PostgreSQL 16 (SQLAlchemy)│
│ ORM:           SQLAlchemy 2.0+           │
│ Migrations:    Alembic                   │
│ Auth:          JWT (python-jose)        │
│ Validation:    Pydantic 2.5+             │
│ Vector DB:     ChromaDB                  │
│ LLM:           Ollama (Llama 3.3/Mistral) │
│ RAG Framework: LangChain / LlamaIndex    │
│ PDF Gen:       ReportLab                 │
│ Email:         SMTP + Jinja2 templates   │
│ Rate Limit:    Custom + Redis (opcional)│
│ Logging:       Structlog                 │
│ Testing:       pytest + pytest-asyncio   │
└─────────────────────────────────────────┘
```

### Frontend (Next.js 14+)
```
┌─────────────────────────────────────────┐
│           NEXT.JS STACK                │
├─────────────────────────────────────────┤
│ Framework:     Next.js 14 (App Router)  │
│ Language:      TypeScript 5+             │
│ Styling:       Tailwind CSS              │
│ UI Library:    shadcn/ui                │
│ State Mgmt:    Zustand                   │
│ Forms:         React Hook Form + Zod     │
│ HTTP Client:   Axios / Fetch             │
│ Charts:        Recharts / MUI X Charts   │
│ Icons:         Lucide React              │
│ Date Utils:    date-fns                  │
│ PDF View:      react-pdf                 │
└─────────────────────────────────────────┘
```

### DevOps
```
┌─────────────────────────────────────────┐
│            DEVOPS STACK                │
├─────────────────────────────────────────┤
│ Container:     Docker Compose            │
│ Orchestration: Docker Swarm (opcional)  │
│ CI/CD:         GitHub Actions            │
│ Monitoring:    Prometheus + Grafana     │
│ Logs:          Loki (opcional)           │
│ Reverse Proxy: Nginx                    │
│ SSL:           Let's Encrypt / Certbot  │
│ Backup:        pg_dump + S3/Glacier     │
└─────────────────────────────────────────┘
```

---

## 📊 Progreso del Proyecto

### Estado General

```
╔══════════════════════════════════════════════════════════════════════════════╗
║                    ECUADOR DATA GUARD - PROYECTO COMPLETO                     ║
╠══════════════════════════════════════════════════════════════════════════════╣
║  FASE 1: Infraestructura     ████████████████████ 100% ✅ Completada          ║
║  FASE 2: Backend Core        ████████████████████ 100% ✅ Completada          ║
║  FASE 3: Módulos de Negocio  ████████████████████ 100% ✅ Completada          ║
║  FASE 4: API (81 endpoints)  ████████████████████ 100% ✅ Completada          ║
║  FASE 5: Frontend Next.js    ████████████████████ 100% ✅ Completada          ║
║  FASE 6: Testing             ████████████████████ 100% ✅ Completada          ║
║  FASE 7: Despliegue          ░░░░░░░░░░░░░░░░░░░░░   0%  ⏳ Pendiente          ║
╚══════════════════════════════════════════════════════════════════════════════╝
```

### Métricas del Proyecto

| Categoría | Archivos | Líneas de Código |
|-----------|----------|------------------|
| Backend Python | ~50 archivos | 15,000+ |
| Frontend TypeScript | ~28 archivos | 5,000+ |
| Tests Backend | 9 archivos | 2,500+ |
| Tests Frontend | 6 archivos | 1,500+ |
| Documentación | 5 archivos | 100,000+ |
| Configuración | 15 archivos | 2,000+ |
| **TOTAL** | **~108 archivos** | **~26,000+** |

### FASE 7: Despliegue (Pendiente)

- [ ] **7.1** Preparación para producción
- [ ] **7.2** Docker para producción
- [ ] **7.3** Infraestructura de producción
- [ ] **7.4** Despliegue de Base de Datos
- [ ] **7.5** Despliegue de Aplicación
- [ ] **7.6** Monitoreo y Alertas

📖 **Ver guía de despliegue**: [docs/instalacion.md](docs/instalacion.md)

---

## 📦 FASE 1-6: Completadas ✅

Las fases 1 a 6 han sido completadas exitosamente:

✅ **FASE 1**: Infraestructura y Base de Datos  
✅ **FASE 2**: Backend Core (JWT, Roles, Rate Limiting)  
✅ **FASE 3**: Módulos de Negocio (GAP, ARCO, RAT, Notificaciones)  
✅ **FASE 4**: API REST (81 endpoints documentados)  
✅ **FASE 5**: Frontend Next.js 14 (28+ archivos TypeScript)  
✅ **FASE 6**: Testing (pytest + Jest + Playwright, 3,400+ líneas)

📖 **Ver detalles de implementación**: [docs/arquitectura.md](docs/arquitectura.md)  
📖 **Ver referencia de API**: [docs/api_documentation.md](docs/api_documentation.md)
  - [ ] Calcular hash SHA-256
  - [ ] Integrar con SPDP (simulado/real)
  - [ ] Tests de validación

- [ ] **2.5** PromptShield (Protección PII)
  - [ ] Crear `PromptShield`
  - [ ] Definir patrones de PII (cédula, email, teléfono)
  - [ ] Implementar sanitización de prompts
  - [ ] Implementar clasificación de PII
  - [ ] Tests de sanitización

- [ ] **2.6** Selector de modelos (Llama 3.3 / Mistral)
  - [ ] Crear `ModelSelector`
  - [ ] Definir mapeo tarea → modelo (`TASK_MODEL_MAPPING`)
  - [ ] Verificar modelos disponibles en Ollama
  - [ ] Implementar lógica de selección
  - [ ] Implementar fallback
  - [ ] Tests de selección de modelo

- [ ] **2.7** Logging estructurado
  - [ ] Configurar `structlog`
  - [ ] Definir formatos (JSON para prod, console para dev)
  - [ ] Configurar logging por módulo
  - [ ] Implementar log de errores con traceback

---

### 🤖 FASE 3: Módulos de Negocio (3 semanas)

- [ ] **3.1** Ingesta de normativa
  - [ ] Crear `SPDPScraper`
  - [ ] Descargar LOPDP PDF
  - [ ] Descargar Resolución SPDP-SPD-2025-0003-R
  - [ ] Descargar Resolución SPDP-SPD-2025-0028-R
  - [ ] Descargar Resolución SPDP-SPD-2025-0040-R
  - [ ] Procesador de PDF (`PDFProcessor`)
  - [ ] Chunker inteligente (por artículos)
  - [ ] Generar embeddings
  - [ ] Indexar en ChromaDB
  - [ ] Tests de ingesta

- [ ] **3.2** Módulo de diagnóstico de brechas
  - [ ] Definir catálogo de obligaciones LOPDP (`OBLIGACIONES_LOPDP`)
  - [ ] Crear `GapAssessor`
  - [ ] Implementar evaluación de obligaciones
  - [ ] Implementar cálculo de score de cumplimiento
  - [ ] Crear `RiskMatrixGenerator` (metodología SPDP)
  - [ ] Crear `MultasCalculator` (1% volumen negocio)
  - [ ] Implementar generación de recomendaciones con RAG
  - [ ] Tests del módulo GAP

- [ ] **3.3** Módulo ARCO-PAL
  - [ ] Crear `ARCOHandler`
  - [ ] Implementar registro de solicitudes
  - [ ] Validar identidad del solicitante
  - [ ] Implementar recuperación de datos
  - [ ] Generar respuestas con IA
  - [ ] Verificar plazo de 15 días
  - [ ] Notificar solicitante
  - [ ] Tests del módulo ARCO

- [ ] **3.4** Módulo RAT
  - [ ] Crear `RATGenerator`
  - [ ] Validar campos obligatorios
  - [ ] Implementar lógica de evaluación de impacto
  - [ ] Generar PDF del RAT
  - [ ] Notificar cambios relevantes
  - [ ] Tests del módulo RAT

- [ ] **3.5** Sistema de notificaciones
  - [ ] Crear `EmailService` (SMTP + Jinja2)
  - [ ] Crear templates HTML para emails
    - [ ] Template de bienvenida
    - [ ] Template de recordatorio DPD
    - [ ] Template de análisis completado
    - [ ] Template de solicitud ARCO pendiente
    - [ ] Template de certificado validado
  - [ ] Crear `ReminderService`
  - [ ] Implementar reglas de recordatorio
  - [ ] Implementar envío programado (Celery/Redis)
  - [ ] Tests de notificaciones

---

### 🔌 FASE 4: API (1-2 semanas)

- [ ] **4.1** Endpoints de autenticación
  - [ ] `POST /api/auth/register` - Registro
  - [ ] `POST /api/auth/login` - Login
  - [ ] `POST /api/auth/refresh` - Refresh token
  - [ ] `POST /api/auth/logout` - Logout
  - [ ] `POST /api/auth/verify-email` - Verificar email
  - [ ] `POST /api/auth/forgot-password` - Recuperar contraseña
  - [ ] `POST /api/auth/reset-password` - Resetear contraseña
  - [ ] `POST /api/auth/dpd/certificate` - Subir certificado DPD
  - [ ] `GET /api/auth/dpd/certificates` - Listar certificados
  - [ ] Tests de endpoints de auth

- [ ] **4.2** Endpoints de diagnóstico de brechas
  - [ ] `POST /api/gap-analyses` - Crear análisis
  - [ ] `GET /api/gap-analyses` - Listar análisis (paginado)
  - [ ] `GET /api/gap-analyses/:id` - Obtener análisis por ID
  - [ ] `PUT /api/gap-analyses/:id` - Actualizar análisis
  - [ ] `DELETE /api/gap-analyses/:id` - Eliminar análisis
  - [ ] `GET /api/gap-analyses/:id/report/pdf` - Descargar PDF
  - [ ] `GET /api/gap-analyses/:id/report/markdown` - Descargar Markdown
  - [ ] Tests de endpoints GAP

- [ ] **4.3** Endpoints ARCO
  - [ ] `POST /api/arco/requests` - Crear solicitud
  - [ ] `GET /api/arco/requests` - Listar solicitudes
  - [ ] `GET /api/arco/requests/:id` - Obtener solicitud
  - [ ] `POST /api/arco/requests/:id/respond` - Responder solicitud
  - [ ] `GET /api/arco/requests/:id/response/pdf` - Descargar respuesta PDF
  - [ ] Tests de endpoints ARCO

- [ ] **4.4** Endpoints RAT
  - [ ] `POST /api/rat/registries` - Crear registro RAT
  - [ ] `GET /api/rat/registries` - Listar registros
  - [ ] `GET /api/rat/registries/:id` - Obtener registro
  - [ ] `PUT /api/rat/registries/:id` - Actualizar registro
  - [ ] `DELETE /api/rat/registries/:id` - Eliminar registro
  - [ ] `GET /api/rat/registries/:id/pdf` - Descargar PDF
  - [ ] Tests de endpoints RAT

- [ ] **4.5** Endpoints de notificaciones
  - [ ] `GET /api/notifications` - Listar notificaciones
  - [ ] `GET /api/notifications/:id` - Obtener notificación
  - [ ] `PUT /api/notifications/:id/read` - Marcar como leída
  - [ ] `PUT /api/notifications/read-all` - Marcar todas como leídas
  - [ ] `GET /api/notifications/preferences` - Obtener preferencias
  - [ ] `PUT /api/notifications/preferences` - Actualizar preferencias
  - [ ] Tests de endpoints de notificaciones

- [ ] **4.6** Endpoints de administración
  - [ ] `GET /api/admin/companies` - Listar empresas
  - [ ] `GET /api/admin/users` - Listar usuarios
  - [ ] `PUT /api/admin/users/:id/role` - Actualizar rol
  - [ ] `POST /api/admin/users/:id/activate` - Activar usuario
  - [ ] `POST /api/admin/users/:id/deactivate` - Desactivar usuario
  - [ ] `GET /api/admin/statistics` - Estadísticas del sistema
  - [ ] Tests de endpoints de admin

- [ ] **4.7** Documentación API
  - [ ] Configurar OpenAPI/Swagger en FastAPI
  - [ ] Agregar descripciones a endpoints
  - [ ] Agregar ejemplos de requests/responses
  - [ ] Documentar códigos de error
  - [ ] Generar cliente API (opcional)

---

### 🎨 FASE 5: Frontend Next.js (2-3 semanas)

- [ ] **5.1** Configuración inicial
  - [ ] Inicializar Next.js 14 (App Router)
  - [ ] Configurar TypeScript
  - [ ] Configurar Tailwind CSS
  - [ ] Instalar shadcn/ui
  - [ ] Configurar ESLint, Prettier
  - [ ] Configurar variables de entorno (.env.local)
  - [ ] Crear estructura de carpetas

- [ ] **5.2** Sistema de autenticación en frontend
  - [ ] Crear `useAuth` hook
  - [ ] Crear `authStore` (Zustand)
  - [ ] Implementar manejo de JWT (localStorage/cookies)
  - [ ] Crear interceptor Axios para auth
  - [ ] Página de Login (`/login`)
  - [ ] Página de Registro (`/register`)
  - [ ] Página de recuperación de contraseña
  - [ ] Componente `ProtectedRoute`
  - [ ] Tests de autenticación frontend

- [ ] **5.3** Dashboard principal
  - [ ] Layout con Sidebar y Header
  - [ ] Cards de métricas principales
  - [ ] Gráfico de cumplimiento (Gauge)
  - [ ] Lista de notificaciones recientes
  - [ ] Lista de diagnósticos recientes
  - [ ] Lista de solicitudes ARCO pendientes

- [ ] **5.4** Página de diagnóstico de brechas
  - [ ] Formulario de nuevo diagnóstico
  - [ ] Checklist de obligaciones
  - [ ] Carga de evidencias
  - [ ] Página de resultados del diagnóstico
  - [ ] Componente `ComplianceGauge`
  - [ ] Componente `RiskMatrixChart`
  - [ ] Tabla de matriz de riesgos
  - [ ] Sección de multas potenciales
  - [ ] Lista de recomendaciones
  - [ ] Botón de descarga PDF
  - [ ] Tests de página GAP

- [ ] **5.5** Página de gestión ARCO
  - [ ] Formulario de solicitud ARCO
  - [ ] Lista de solicitudes (con filtros)
  - [ ] Vista detallada de solicitud
  - [ ] Formulario de respuesta
  - [ ] Vista previa de respuesta
  - [ ] Descarga de respuesta PDF
  - [ ] Tests de página ARCO

- [ ] **5.6** Página de gestión RAT
  - [ ] Formulario de nuevo registro RAT
  - [ ] Lista de registros (con filtros)
  - [ ] Vista detallada de registro
  - [ ] Formulario de edición
  - [ ] Descarga de PDF del RAT
  - [ ] Tests de página RAT

- [ ] **5.7** Centro de notificaciones
  - [ ] Lista de notificaciones (con filtros)
  - [ ] Componente `NotificationCard`
  - [ ] Acción de marcar como leída
  - [ ] Preferencias de notificación
  - [ ] Configuración de recordatorios
  - [ ] Tests de notificaciones

- [ ] **5.8** Página de configuración
  - [ ] Perfil de usuario
  - [ ] Cambio de contraseña
  - [ ] Preferencias de email
  - [ ] Información de la empresa
  - [ ] Gestión de usuarios (para empresa_admin)
    - [ ] Lista de usuarios
    - [ ] Formulario de invitación
    - [ ] Selector de roles
  - [ ] Subida de certificado DPD
    - [ ] Componente `DPDValidationForm`
    - [ ] Vista de certificados
  - [ ] Tests de configuración

- [ ] **5.9** UI Components
  - [ ] `Header` (navegación, perfil)
  - [ ] `Sidebar` (menú principal)
  - [ ] `Footer`
  - [ ] `LoadingSpinner`
  - [ ] `ErrorBoundary`
  - [ ] `EmptyState`
  - [ ] `Pagination`
  - [ ] `SearchBar`
  - [ ] `FilterBar`

---

### 🧪 FASE 6: Integración y Testing (1-2 semanas)

- [ ] **6.1** Tests unitarios Backend
  - [ ] Tests de `AuthHandler` (100% cobertura)
  - [ ] Tests de `GapAssessor` (100% cobertura)
  - [ ] Tests de `RiskMatrixGenerator` (100% cobertura)
  - [ ] Tests de `MultasCalculator` (100% cobertura)
  - [ ] Tests de `DPDValidator` (100% cobertura)
  - [ ] Tests de `EmailService` (100% cobertura)
  - [ ] Tests de repositorios (80%+ cobertura)
  - [ ] Tests de servicios de dominio (80%+ cobertura)

- [ ] **6.2** Tests de integración Backend
  - [ ] Test flujo completo de autenticación
  - [ ] Test flujo completo de diagnóstico
  - [ ] Test flujo completo de ARCO
  - [ ] Test flujo completo de RAT
  - [ ] Test integración con Ollama
  - [ ] Test integración con ChromaDB
  - [ ] Test integración con PostgreSQL
  - [ ] Test integración de email (mock)

- [ ] **6.3** Tests Frontend
  - [ ] Tests unitarios de componentes (Jest + React Testing Library)
  - [ ] Tests de hooks personalizados
  - [ ] Tests de stores (Zustand)
  - [ ] Tests de utilidades
  - [ ] Cobertura mínima: 70%

- [ ] **6.4** Tests E2E
  - [ ] Flujo: Registro → Login → Dashboard
  - [ ] Flujo: Crear diagnóstico → Ver resultados
  - [ ] Flujo: Crear solicitud ARCO → Responder
  - [ ] Flujo: Crear registro RAT
  - [ ] Flujo: Subir certificado DPD
  - [ ] Tests con Playwright o Cypress

- [ ] **6.5** Performance Testing
  - [ ] Tests de carga de API (Locust/k6)
  - [ ] Tests de renderizado frontend (Lighthouse)
  - [ ] Optimizar queries de base de datos
  - [ ] Implementar caching donde sea necesario

- [ ] **6.6** Security Testing
  - [ ] OWASP ZAP scan
  - [ ] Tests de SQL injection
  - [ ] Tests de XSS
  - [ ] Tests de CSRF
  - [ ] Tests de rate limiting
  - [ ] Tests de autenticación/autorización

---

### 🚀 FASE 7: Despliegue (1 semana)

📖 **Ver guía completa de despliegue**: [docs/instalacion.md](docs/instalacion.md)

---

### 📚 FASE 8: Post-Despliegue (Continuo)

- [ ] **8.1** Mantenimiento
  - [ ] Actualizar dependencias regularmente
  - [ ] Monitorear uso de recursos
  - [ ] Revisar logs de errores
  - [ ] Revisar métricas de performance
  - [ ] Planificar escalabilidad

- [ ] **8.2** Mejoras continuas
  - [ ] Recopilar feedback de usuarios
  - [ ] Priorizar mejoras
  - [ ] Implementar nuevas features
  - [ ] Optimizar existentes
  - [ ] Refactorizar cuando sea necesario

- [ ] **8.3** Soporte
  - [ ] Responder tickets de soporte
  - [ ] Resolver bugs reportados
  - [ ] Documentar soluciones comunes
  - [ ] Crear FAQs

---

## 🛠️ Configuración Inicial

### Requisitos Previos

```bash
# Backend
Python 3.11+
PostgreSQL 16+
Ollama (con modelos llama3.3 y mistral)

# Frontend
Node.js 20+
npm o pnpm

# DevOps
Docker 24+
Docker Compose 2+
```

### Instalación Rápida (Docker Compose)

```bash
# 1. Clonar repositorio
git clone https://github.com/tu-usuario/proteccion-datos-personales.git
cd proteccion-datos-personales

# 2. Configurar variables de entorno
cp .env.example .env
# Editar .env con tus valores

# 3. Iniciar servicios con Docker Compose
docker-compose up -d

# 4. Esperar a que los servicios estén listos
docker-compose ps

# 5. Acceder a la aplicación
# Frontend: http://localhost:3000
# Backend API: http://localhost:8000/docs
# Ollama: http://localhost:11434
```

### Desarrollo Local

```bash
# Backend
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn api.main:app --reload

# Frontend
cd frontend
npm install
npm run dev
```

📖 **Ver guía detallada**: [docs/instalacion.md](docs/instalacion.md)

### Instalación Rápida

```bash
# 1. Clonar repositorio
git clone https://github.com/tu-usuario/proteccion-datos-personales.git
cd proteccion-datos-personales

# 2. Configurar variables de entorno
cp .env.example .env
# Editar .env con tus valores

# 3. Iniciar servicios con Docker Compose
docker-compose up -d

# 4. Esperar a que los servicios estén listos
docker-compose ps

# 5. Ejecutar migraciones
docker-compose exec backend alembic upgrade head

# 6. Acceder a la aplicación
# Frontend: http://localhost:3000
# Backend API: http://localhost:8000/docs
# Ollama: http://localhost:11434
```

### Desarrollo Local

```bash
# Backend
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn api.main:app --reload

# Frontend
cd frontend
npm install
npm run dev
```

---

## 📖 Documentación

| Documento | Descripción | Estado |
|-----------|-------------|--------|
| [README.md](README.md) | Documentación principal | ✅ Completado |
| [docs/arquitectura.md](docs/arquitectura.md) | Arquitectura técnica detallada | ✅ Completado |
| [docs/api_documentation.md](docs/api_documentation.md) | Referencia API REST (81 endpoints) | ✅ Completado |
| [docs/instalacion.md](docs/instalacion.md) | Guía de instalación y despliegue | ✅ Completado |
| [docs/manual_usuario.md](docs/manual_usuario.md) | Manual para usuarios finales | ✅ Completado |
| [docs/desarrollo.md](docs/desarrollo.md) | Guía para desarrolladores | ✅ Completado |
| [AGENTES.md](AGENTES.md) | Principios de Gentleman Architecture | ✅ Completado |

### 🚀 Inicio Rápido

```bash
# Clonar repositorio
git clone https://github.com/tu-usuario/proteccion-datos-personales.git
cd proteccion-datos-personales

# Configurar variables de entorno
cp .env.example .env

# Iniciar con Docker Compose
docker-compose up -d

# Acceder a la aplicación
# Frontend: http://localhost:3000
# Backend API: http://localhost:8000/docs
```

---

## 🤝 Contribución

### Código de Conducta

Este proyecto se adhiere a los principios de **Gentleman Architecture**:

1. 🎩 **Trata a tu código con respeto**: Código limpio y bien documentado
2. 🤝 **Trata a tu equipo con respeto**: Feedback constructivo
3. 🧪 **Tests first**: Si cambias comportamiento, actualiza tests primero
4. 📖 **Documenta lo que construyes**: README actualizado, comentarios útiles
5. 🚦 **Respecta el proceso**: Branch model, PR reviews, CI/CD

### Flujo de Contribución

1. Fork el repositorio
2. Crea una branch para tu feature (`feature/awesome-feature`)
3. Escribe tests (TDD)
4. Escribe el código
5. Asegúrate que todos los tests pasen
6. Crea un Pull Request con el template correspondiente
7. Espera la revisión

### Convenciones de Commits

```
feat: agregar módulo de validación de certificados DPD
fix: corregir cálculo de multas para empresas grandes
docs: actualizar README.md con nuevas instrucciones
test: agregar tests unitarios para GapAnalyzer
refactor: simplificar lógica de RateLimiter
chore: actualizar dependencias a últimas versiones
style: formatear código con black
perf: optimizar queries de base de datos
ci: agregar workflow de GitHub Actions
```

---

## 📄 Licencia

Este proyecto está licenciado bajo la Licencia MIT - ver el archivo [LICENSE](LICENSE) para detalles.

---

## 👥 Autores

- **Statick** - *Arquitectura y desarrollo inicial*

---

## 🙏 Agradecimientos

- **Gentleman Architecture** - Por inspirar una arquitectura elegante y mantenible
- **Robert C. Martin (Uncle Bob)** - Por Clean Code y Clean Architecture
- **Eric Evans** - Por Domain-Driven Design
- **SPDP Ecuador** - Por la normativa de protección de datos personales

---

## 📞 Contacto

- **Email**: support@ecuatordataguard.ec
- **Website**: https://ecuatordataguard.ec
- **Issues**: [GitHub Issues](https://github.com/tu-usuario/proteccion-datos-personales/issues)

---

## 🎯 Roadmap

### Q1 2025
- ✅ Infraestructura base
- 🔄 Módulo de diagnóstico de brechas
- 🔄 Módulo ARCO-PAL

### Q2 2025
- 🔄 Módulo RAT
- 🔄 Sistema de notificaciones
- 🔄 Frontend MVP

### Q3 2025
- 🔄 Integración y testing
- 🔄 Despliegue beta
- 🔄 Feedback early adopters

### Q4 2025
- 🔄 Lanzamiento oficial
- 🔄 Documentación completa
- 🔄 Soporte 24/7

---

**🇪🇨 Ecuador Data Guard - Protegiendo datos personales con inteligencia artificial local**
