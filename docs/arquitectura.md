# Documentación de Arquitectura

## Ecuador Data Guard

**Versión:** 1.0.0  
**Última actualización:** Enero 2025  
**Autor:** Ecuador Data Guard Team

---

## Tabla de Contenidos

1. [Visión General](#visión-general)
2. [Arquitectura del Sistema](#arquitectura-del-sistema)
3. [Componentes de Backend](#componentes-de-backend)
4. [Componentes de Frontend](#componentes-de-frontend)
5. [Base de Datos](#base-de-datos)
6. [Infraestructura](#infraestructura)
7. [Seguridad](#seguridad)
8. [Modelos de IA](#modelos-de-ia)
9. [Flujos de Datos](#flujos-de-datos)

---

## 1. Visión General

### 1.1 Propósito del Sistema

Ecuador Data Guard es una plataforma de inteligencia artificial local (On-Premise) diseñada para ayudar a las empresas en Ecuador a cumplir con la Ley Orgánica de Protección de Datos Personales (LOPDP). El sistema proporciona herramientas automatizadas para:

- **Diagnóstico de Brechas**: Análisis automatizado del nivel de cumplimiento LOPDP
- **Gestión ARCO-PAL**: Manejo de solicitudes de derechos de Acceso, Rectificación, Cancelación y Oposición
- **Registros RAT**: Generación automática de Registros de Actividades de Tratamiento
- **Alertas de Cumplimiento**: Recordatorios automáticos de plazos críticos
- **Cálculo de Multas**: Estimación de sanciones potenciales

### 1.2 Alcance

El sistema está diseñado para:

- **Empresas medianas y grandes** en Ecuador
- **Delegados de Protección de Datos (DPD)** externos e internos
- **Consultores** en cumplimiento de protección de datos
- **Auditores** de la Superintendencia de Datos Personales (SPDP)

### 1.3 Normativa Implementada

| Norma | Descripción | Estado |
|-------|-------------|--------|
| LOPDP | Ley Orgánica de Protección de Datos Personales | ✅ Implementada |
| SPDP-SPD-2025-0003-R | Gestión de Riesgos | ✅ Implementada |
| SPDP-SPD-2025-0028-R | Reglamento DPD | ✅ Implementada |
| SPDP-SPD-2025-0040-R | Privacidad desde el Diseño | ✅ Implementada |

---

## 2. Arquitectura del Sistema

### 2.1 Arquitectura Hexagonal (Puertos y Adaptadores)

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                         PRESENTATION LAYER                                   │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────────────────┐ │
│  │   Frontend      │  │   FastAPI API   │  │      Email Service          │ │
│  │   (Next.js)     │  │   (REST)        │  │      (SMTP)                 │ │
│  └─────────────────┘  └─────────────────┘  └─────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                        APPLICATION LAYER                                     │
│  ┌─────────────────────────────────────────────────────────────────────────┐│
│  │                      USE CASES                                           ││
│  │  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐   ││
│  │  │   Gap       │  │   ARCO-PAL  │  │     RAT     │  │  Notificaciones│
│  │  │  Analysis   │  │   Handler   │  │  Generator  │  │    Service    │ │
│  │  └─────────────┘  └─────────────┘  └─────────────┘  └─────────────┘   ││
│  └─────────────────────────────────────────────────────────────────────────┘│
└─────────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                           DOMAIN LAYER                                       │
│  ┌─────────────────────────────────────────────────────────────────────────┐│
│  │                      DOMAIN SERVICES                                     ││
│  │  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐   ││
│  │  │  Entities   │  │Value Objects│  │  Aggregates │  │  Repositories│  ││
│  │  │(Company,    │  │ (Obligation,│  │             │  │              │  ││
│  │  │   User,     │  │  RiskMatrix)│  │             │  │              │  ││
│  │  │   RAT)      │  │             │  │             │  │              │  ││
│  │  └─────────────┘  └─────────────┘  └─────────────┘  └─────────────┘   ││
│  └─────────────────────────────────────────────────────────────────────────┘│
└─────────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                      INFRASTRUCTURE LAYER                                    │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────────────────┐ │
│  │   PostgreSQL    │  │    ChromaDB     │  │         Ollama              │ │
│  │   (Database)    │  │  (Vector Store) │  │    (LLM - Local AI)         │ │
│  └─────────────────┘  └─────────────────┘  └─────────────────────────────┘ │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────────────────┐ │
│  │     Redis       │  │   File System   │  │       External APIs         │ │
│  │  (Rate Limiting)│  │    (Storage)    │  │       (SPDP)                │ │
│  └─────────────────┘  └─────────────────┘  └─────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────────────────┘
```

### 2.2 Principios de Diseño

1. **Separación de Responsabilidades**: Cada capa tiene una responsabilidad específica
2. **Inversión de Dependencias**: Las capas internas no dependen de las externas
3. **Acoplamiento Débil**: Componentes intercambiables mediante puertos
4. **Testabilidad**: Cada capa puede ser probada de forma aislada
5. **On-Premise**: Todos los servicios operan localmente sin dependencia de cloud público

### 2.3 Tecnologías por Capa

| Capa | Tecnología | Versión |
|------|------------|---------|
| **Presentation** | Next.js | 14.2.3 |
| **Presentation** | FastAPI | 0.109+ |
| **Application** | Python | 3.11+ |
| **Domain** | Python (Pure Business Logic) | 3.11+ |
| **Infrastructure** | PostgreSQL | 16 |
| **Infrastructure** | ChromaDB | Latest |
| **Infrastructure** | Ollama | Latest |

---

## 3. Componentes de Backend

### 3.1 Estructura de Directorios

```
backend/
├── api/                    # Capa de presentación (FastAPI)
│   ├── main.py            # Aplicación FastAPI principal
│   ├── deps.py            # Dependencias globales
│   ├── middleware/        # Middleware (rate_limiter)
│   └── routers/           # Controladores/API endpoints
│       ├── auth.py        # Autenticación
│       ├── gap_analysis.py # Diagnóstico de brechas
│       ├── arco.py        # ARCO-PAL
│       ├── rat.py         # Registros RAT
│       ├── notifications.py # Notificaciones
│       └── admin.py       # Administración
│
├── auth/                   # Núcleo de autenticación
│   ├── auth_handler.py    # JWT + bcrypt
│   ├── dependencies.py    # FastAPI dependencies
│   └── role_manager.py    # Gestión de roles y permisos
│
├── core/                   # Servicios transversales
│   ├── prompt_shield.py   # Protección PII
│   ├── model_selector.py  # Selección de modelos LLM
│   └── vector_store.py    # Gestor ChromaDB
│
├── database/              # Persistencia
│   ├── models/           # Modelos SQLAlchemy
│   └── schemas/          # Esquemas Pydantic
│
├── modules/               # Casos de uso del dominio
│   ├── gap_analysis/     # Diagnóstico LOPDP
│   ├── arco_pal/         # Derechos ARCO-PAL
│   ├── rat_registry/     # Registros RAT
│   ├── notifications/    # Sistema de notificaciones
│   └── normative_fetcher/# Ingesta de normativa
│
├── config/                # Configuración
│   ├── settings.py       # Configuración principal
│   ├── chroma_config.py  # Configuración ChromaDB
│   └── logging_config.py # Configuración de logging
│
├── tests/                 # Tests
│   ├── unit/             # Tests unitarios
│   ├── integration/      # Tests de integración
│   └── fixtures/         # Fixtures de test
│
└── alembic/              # Migraciones de base de datos
```

### 3.2 Sistema de Autenticación

#### 3.2.1 Flujo de Autenticación JWT

```
┌──────────┐     ┌──────────────────┐     ┌────────────────────┐     ┌──────────┐
│  Client  │ ──▶ │   POST /login    │ ──▶ │  AuthHandler       │ ──▶ │  Postgre │
│          │     │  {email, password}│     │  (verify_password) │     │  SQL    │
└──────────┘     └──────────────────┘     └────────────────────┘     └──────────┘
                              │                    │
                              ▼                    ▼
                       ┌──────────────────┐  ┌────────────────────┐
                       │  200 OK          │  │  JWT Encode        │
                       │ {access_token,   │  │  (HS256, exp:30m)  │
                       │  refresh_token}  │  └────────────────────┘
                       └──────────────────┘
```

#### 3.2.2 Componentes de Auth

| Componente | Responsabilidad | Líneas |
|------------|-----------------|--------|
| `AuthHandler` | Encriptación, tokens JWT, verificación | 358 |
| `RoleManager` | Matriz de permisos por rol | 327 |
| `AuthDependencies` | FastAPI dependencies para auth | 313 |

#### 3.2.3 Roles y Permisos

```python
ROLE_PERMISSIONS = {
    UserRole.ADMIN: {
        "create_diagnostics", "view_all_diagnostics",
        "generate_reports", "download_reports",
        "create_arco", "process_arco", "view_arco",
        "create_rat", "edit_rat", "view_rat",
        "manage_users", "invite_users",
        "admin_access", "view_statistics",
        "dpd_audit", "dpd_certify",
    },
    UserRole.DPD: {
        "create_diagnostics", "view_all_diagnostics",
        "generate_reports", "process_arco",
        "create_rat", "edit_rat",
        "view_statistics", "dpd_audit", "dpd_certify",
    },
    UserRole.EMPRESA_ADMIN: {
        "create_diagnostics", "view_own_diagnostics",
        "generate_reports", "process_arco",
        "create_rat", "edit_rat",
        "manage_users", "invite_users",
    },
    UserRole.EMPRESA_USER: {
        "create_diagnostics", "view_own_diagnostics",
        "generate_reports", "view_arco",
        "create_rat", "view_rat",
    },
    UserRole.CONSULTOR: {
        "create_diagnostics", "view_all_diagnostics",
        "generate_reports", "view_arco", "view_rat",
    },
}
```

### 3.3 Rate Limiting

#### 3.3.1 Límites por Rol

| Rol | Peticiones/minuto | Peticiones/hora | Peticiones/día |
|-----|-------------------|-----------------|----------------|
| ADMIN | 1000 | 10,000 | 100,000 |
| DPD | 500 | 5,000 | 50,000 |
| EMPRESA_ADMIN | 200 | 2,000 | 20,000 |
| EMPRESA_USER | 100 | 1,000 | 10,000 |
| CONSULTOR | 150 | 1,500 | 15,000 |

#### 3.3.2 Componentes

```python
# Rate Limiter con Redis (opcional)
class RateLimiter:
    async def check_rate_limit(self, user_id: str, role: UserRole) -> bool:
        """Verifica si el usuario puede realizar la petición"""
        
    async def check_endpoint_limit(self, user_id: str, endpoint: str) -> bool:
        """Verifica límites específicos por endpoint"""
        
    async def check_monthly_limit(self, user_id: str, company_id: str) -> bool:
        """Verifica límite mensual de análisis"""
```

### 3.4 Módulo de Diagnóstico de Brechas

#### 3.4.1 Catálogo de Obligaciones LOPDP

| ID | Obligación | Categoría | Prioridad | Peso |
|----|------------|-----------|-----------|------|
| DPD_REGISTRADO | DPD Registrado ante SPDP | Gobierno | CRÍTICO | 0.9 |
| RAT_COMPLETO | Registro de Actividades de Tratamiento | Gobierno | CRÍTICO | 0.9 |
| ARCO_15_DIAS | Respuesta ARCO en 15 días | Derechos | CRÍTICO | 0.9 |
| NOTIFICACION_BRECHAS | Notificación brechas 72h | Seguridad | CRÍTICO | 0.9 |
| POLITICA_PRIVACIDAD | Política de Privacidad | Transparencia | ALTO | 0.7 |
| CONSENTIMIENTO_VERIFICABLE | Consentimiento Verificable | Legal | ALTO | 0.7 |
| MEDIDAS_SEGURIDAD | Medidas de Seguridad | Seguridad | ALTO | 0.7 |
| DEBER_SECRETO | Deber de Secreto | Legal | ALTO | 0.7 |
| PORTABILIDAD_DATOS | Portabilidad de Datos | Derechos | MEDIO | 0.5 |
| COOKIES_CONSENTIMIENTO | Consentimiento Cookies | Transparencia | MEDIO | 0.5 |

#### 3.4.2 Flujo de Evaluación

```
┌─────────────┐     ┌──────────────────┐     ┌────────────────────┐     ┌──────────┐
│  Request    │ ──▶ │  GapAssessor     │ ──▶ │  15 Obligaciones   │ ──▶ │  Score   │
│  {checklist}│     │  evaluate()      │     │  evaluadas         │     │  Calculado│
└─────────────┘     └──────────────────┘     └────────────────────┘     └──────────┘
                           │                       │
                           ▼                       ▼
                    ┌──────────────────┐    ┌────────────────────┐
                    │  RiskMatrix      │    │  GapAssessor       │
                    │  Generator       │    │  (evaluación real) │
                    └──────────────────┘    └────────────────────┘
```

### 3.5 Módulo ARCO-PAL

#### 3.5.1 Derechos Implementados

| Derecho | Descripción | Plazo |
|---------|-------------|-------|
| **ACCESS** | Acceso a datos personales | 15 días |
| **RECTIFICATION** | Rectificación de datos inexactos | 15 días |
| **CANCELLATION** | Cancelación de datos | 15 días |
| **OPPOSITION** | Oposición al tratamiento | 15 días |
| **PORTABILITY** | Portabilidad de datos | 15 días |

#### 3.5.2 Flujo de Solicitud ARCO

```
┌─────────────┐     ┌──────────────────┐     ┌────────────────────┐     ┌──────────┐
│  Submit     │ ──▶ │  Identity        │ ──▶ │  ARCO Request      │ ──▶ │  15 días │
│  Request    │     │  Verification    │     │  Created           │     │  deadline│
└─────────────┘     └──────────────────┘     └────────────────────┘     └──────────┘
                           │                       │
                           ▼                       ▼
                    ┌──────────────────┐    ┌────────────────────┐
                    │  Email           │    │  Response          │
                    │  Confirmation    │    │  Generator (AI)    │
                    └──────────────────┘    └────────────────────┘
```

### 3.6 Módulo RAT (Registro de Actividades de Tratamiento)

#### 3.6.1 Componentes del RAT

| Campo | Tipo | Descripción |
|-------|------|-------------|
| Identificación | String | Nombre de la actividad |
| Finalidad | String | Propósito del tratamiento |
| Categorías | Array | Tipos de datos procesados |
| Base Legal | Enum | CONTRACT, CONSENT, LEGAL, etc. |
| Destinatarios | Array | Terceros que acceden |
| Transferencias | Boolean | Datos internacionales |
| Medidas | String | Medidas de seguridad |

#### 3.6.2 Validación de Completitud

```python
class RATValidator:
    def validate_completeness(self, rat: RAT) -> dict:
        """Valida que el RAT tenga todos los campos requeridos"""
        
    def check_required_fields(self, rat: RAT) -> list:
        """Verifica campos obligatorios"""
        
    def calculate_completeness_score(self, rat: RAT) -> float:
        """Calcula score de completitud (0-1)"""
```

### 3.7 Sistema de Notificaciones

#### 3.7.1 Tipos de Notificación

| Tipo | Descripción | Trigger |
|------|-------------|---------|
| DEADLINE_REMINDER | Recordatorio de plazo | 30, 15, 7 días antes |
| GAP_COMPLETED | Diagnóstico completado | Fin de análisis |
| ARCO_REQUEST | Nueva solicitud ARCO | Creación de solicitud |
| RAT_UPDATED | RAT actualizado | Modificación de RAT |
| SYSTEM_ALERT | Alerta del sistema | Eventos críticos |

#### 3.7.2 Templates de Email

1. **Bienvenida** - Nuevo usuario registrado
2. **Recordatorio DPD** - Certificado próximo a vencer
3. **Diagnóstico Completado** - Resultados de análisis
4. **Solicitud ARCO Pendiente** - Requiere respuesta
5. **Certificado Validado** - DPD aprobado por SPDP
6. **Alerta de Brecha** - Posible incumplimiento
7. **Informe Mensual** - Resumen de cumplimiento
8. **Recordatorio 72h** - Plazo brechas SPDP
9. **Actualización RAT** - Cambios en registro
10. **Invitación** - Nuevo usuario invitado

---

## 4. Componentes de Frontend

### 4.1 Estructura de Directorios

```
frontend/
├── src/
│   ├── app/                    # Next.js App Router
│   │   ├── layout.tsx          # Root layout
│   │   ├── page.tsx            # Landing page
│   │   ├── globals.css         # Estilos globales
│   │   └── auth/
│   │       └── login/
│   │           └── page.tsx    # Página de login
│   │   └── dashboard/
│   │       ├── layout.tsx      # Dashboard layout
│   │       ├── page.tsx        # Dashboard principal
│   │       └── gap-analysis/
│   │           └── page.tsx    # Página de diagnóstico
│   │
│   ├── components/
│   │   ├── ui/                 # Componentes base (shadcn/ui)
│   │   │   ├── Button.tsx
│   │   │   ├── Card.tsx
│   │   │   ├── Input.tsx
│   │   │   ├── Label.tsx
│   │   │   ├── Badge.tsx
│   │   │   ├── Progress.tsx
│   │   │   ├── Select.tsx
│   │   │   ├── Alert.tsx
│   │   │   ├── Toast.tsx
│   │   │   └── index.ts
│   │   │
│   │   └── layout/             # Componentes de layout
│   │       ├── Sidebar.tsx
│   │       ├── Header.tsx
│   │       ├── DashboardLayout.tsx
│   │       └── index.ts
│   │
│   ├── lib/                    # Utilidades
│   │   └── utils.ts            # Funciones helper (cn, formatDate, etc.)
│   │
│   ├── types/                  # Tipos TypeScript
│   │   └── index.ts            # Todos los tipos del proyecto
│   │
│   ├── services/               # Servicios
│   │   └── api.ts              # Cliente Axios configurado
│   │
│   └── store/                  # Estado global (Zustand)
│       ├── authStore.ts
│       ├── notificationStore.ts
│       └── uiStore.ts
│
├── tests/                      # Tests
│   ├── unit/
│   ├── components/
│   └── e2e/
│
├── package.json
├── tsconfig.json
├── tailwind.config.ts
├── jest.config.js
└── playwright.config.ts
```

### 4.2 Stack Tecnológico Frontend

| Categoría | Tecnología | Versión | Propósito |
|-----------|------------|---------|-----------|
| Framework | Next.js | 14.2.3 | React framework con App Router |
| Lenguaje | TypeScript | 5.4.5 | Tipado estático |
| Estilos | Tailwind CSS | 3.4.3 | Utility-first CSS |
| UI Components | shadcn/ui | Latest | Componentes accesibles |
| State Management | Zustand | 4.5.2 | Estado global ligero |
| Formularios | React Hook Form | 7.51.5 | Manejo de formularios |
| Validación | Zod | 3.23.8 | Esquemas de validación |
| HTTP Client | Axios | 1.7.2 | Cliente HTTP |
| Charts | Recharts | 2.12.7 | Gráficos y visualizaciones |
| Iconos | Lucide React | 0.378.0 | Iconos SVG |
| Fechas | date-fns | 3.6.0 | Manipulación de fechas |

### 4.3 Arquitectura de Estado

#### 4.3.1 Stores de Zustand

```typescript
// Auth Store
interface AuthState {
  user: User | null
  tokens: AuthTokens | null
  isAuthenticated: boolean
  isLoading: boolean
  
  setAuth: (user: User, tokens: AuthTokens) => void
  logout: () => void
  updateUser: (user: Partial<User>) => void
  setLoading: (loading: boolean) => void
}

// Notification Store
interface NotificationState {
  notifications: Notification[]
  unreadCount: number
  fetchNotifications: () => Promise<void>
  markAsRead: (id: string) => Promise<void>
  markAllAsRead: () => Promise<void>
}

// UI Store
interface UIState {
  sidebarOpen: boolean
  theme: 'light' | 'dark'
  toggleSidebar: () => void
  setTheme: (theme: 'light' | 'dark') => void
}
```

### 4.4 Componentes UI

#### 4.4.1 Componentes Base (shadcn/ui)

| Componente | Descripción | Props principales |
|------------|-------------|-------------------|
| Button | Botón interactivo | variant, size, disabled |
| Card | Contenedor con borde | className, children |
| Input | Campo de texto | type, placeholder, error |
| Label | Etiqueta de formulario | htmlFor, children |
| Badge | Etiqueta estado | variant, children |
| Progress | Barra de progreso | value, max |
| Select | Selector desplegable | options, value, onChange |
| Alert | Mensaje de alerta | variant, title, description |
| Toast | Notificación toast | title, description, type |

#### 4.4.2 Componentes de Layout

```typescript
// Dashboard Layout
interface DashboardLayoutProps {
  children: React.ReactNode
  sidebarItems: SidebarItem[]
  user: User
}

// Sidebar
interface SidebarProps {
  items: SidebarItem[]
  currentPath: string
  onNavigate: (path: string) => void
}

// Header
interface HeaderProps {
  user: User
  notifications: number
  onLogout: () => void
  onToggleSidebar: () => void
```

### 4.5 Sistema de Rutas

| Ruta | Componente | Protegida | Descripción |
|------|------------|-----------|-------------|
| `/` | LandingPage | No | Página principal |
| `/auth/login` | LoginPage | No | Inicio de sesión |
| `/auth/register` | RegisterPage | No | Registro |
| `/dashboard` | Dashboard | Sí | Panel principal |
| `/dashboard/gap-analysis` | GapAnalysisPage | Sí | Diagnóstico |
| `/dashboard/arco` | ARCOPage | Sí | Gestión ARCO |
| `/dashboard/rat` | RATPage | Sí | Registros RAT |
| `/dashboard/notifications` | NotificationsPage | Sí | Centro de notificaciones |
| `/dashboard/settings` | SettingsPage | Sí | Configuración |

---

## 5. Base de Datos

### 5.1 Modelo de Datos

#### 5.1.1 Diagrama Entidad-Relación Simplificado

```
┌─────────────────┐       ┌─────────────────┐
│     Company     │───────│      User       │
│  (empresa)      │  1:N  │  (usuarios)     │
└─────────────────┘       └─────────────────┘
      │                         │
      │ N:1                     │ N:1
      ▼                         ▼
┌─────────────────┐       ┌─────────────────┐
│  DPDCertificate │       │   GapAnalysis   │
│  (certificados) │       │  (diagnósticos) │
└─────────────────┘       └─────────────────┘
                                  │
                                  │ 1:N
                                  ▼
                         ┌─────────────────┐
                         │  ARCORequest    │
                         │ (solicitudes)   │
                         └─────────────────┘
```

#### 5.1.2 Tablas Principales

| Tabla | Descripción | Columnas Clave |
|-------|-------------|----------------|
| `companies` | Empresas registradas | ruc, nombre, volumen_negocio |
| `users` | Usuarios del sistema | email, role, company_id |
| `dpd_certificates` | Certificados DPD | numero_registro, estado |
| `gap_analyses` | Diagnósticos de brechas | overall_score, company_id |
| `arco_requests` | Solicitudes ARCO-PAL | right, status, deadline |
| `rat_registries` | Registros RAT | company_id, status |
| `notifications` | Notificaciones | user_id, type, is_read |
| `reminder_rules` | Reglas de recordatorio | company_id, trigger_date |
| `company_rate_limits` | Límites por empresa | max_analyses, current_count |
| `usage_logs` | Logs de uso | user_id, action, timestamp |

### 5.2 Índices

```sql
-- Índices para optimización de consultas frecuentes
CREATE INDEX idx_companies_ruc ON companies(ruc);
CREATE INDEX idx_users_company ON users(company_id);
CREATE INDEX idx_gap_analyses_company ON gap_analyses(company_id);
CREATE INDEX idx_ arco_requests_status ON arco_requests(status);
CREATE INDEX idx_notifications_user ON notifications(user_id, is_read);
CREATE INDEX idx_uso_logs_timestamp ON usage_logs(timestamp);
```

### 5.3 Migraciones (Alembic)

```python
# Estructura de migración típica
def upgrade():
    op.create_table(
        'companies',
        Column('id', Integer, primary_key=True),
        Column('nombre', String(255), nullable=False),
        Column('ruc', String(13), unique=True, nullable=False),
        # ... más columnas
    )
```

---

## 6. Infraestructura

### 6.1 Docker Compose (Desarrollo)

```yaml
services:
  postgres:
    image: postgres:16-alpine
    ports:
      - "5432:5432"
    environment:
      - POSTGRES_DB=ecuador_data_guard
      - POSTGRES_USER=admin
      - POSTGRES_PASSWORD=changeme
    volumes:
      - postgres_data:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U admin"]
      interval: 10s
      timeout: 5s
      retries: 5

  ollama:
    image: ollama/ollama:latest
    ports:
      - "11434:11434"
    volumes:
      - ollama_data:/root/.ollama
    environment:
      - OLLAMA_MODELS=llama3.3,mistral

  backend:
    build: ./backend
    ports:
      - "8000:8000"
    depends_on:
      postgres:
        condition: service_healthy
      ollama:
        condition: service_healthy
    environment:
      - DATABASE_URL=postgresql+psycopg2://admin:changeme@postgres:5432/ecuador_data_guard
      - OLLAMA_HOST=http://ollama:11434

  frontend:
    build: ./frontend
    ports:
      - "3000:3000"
    depends_on:
      - backend

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data

volumes:
  postgres_data:
  ollama_data:
  redis_data:
```

### 6.2 Servicios Externos

| Servicio | Puerto | Propósito |
|----------|--------|-----------|
| PostgreSQL | 5432 | Base de datos relacional |
| Ollama | 11434 | Modelos LLM locales |
| ChromaDB | 8001 | Vector store (opcional) |
| Redis | 6379 | Rate limiting (opcional) |
| Backend API | 8000 | API REST |
| Frontend | 3000 | Aplicación web |

### 6.3 Variables de Entorno

```bash
# Base de datos
DATABASE_URL=postgresql+psycopg2://admin:changeme@localhost:5432/ecuador_data_guard

# Seguridad
SECRET_KEY=your-secret-key-here
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7

# Ollama
OLLAMA_HOST=http://localhost:11434
OLLAMA_MODEL=llama3.3

# ChromaDB
CHROMA_PERSIST_DIR=./data/chroma_db
CHROMA_HOST=localhost
CHROMA_PORT=8001

# Email
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-app-password

# Frontend
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_ENVIRONMENT=development
```

---

## 7. Seguridad

### 7.1 Autenticación

```python
class AuthHandler:
    def create_access_token(self, data: dict) -> str:
        """Crea JWT token con expiración de 30 minutos"""
        
    def create_refresh_token(self, data: dict) -> str:
        """Crea refresh token con expiración de 7 días"""
        
    def verify_password(self, plain: str, hashed: str) -> bool:
        """Verifica contraseña con bcrypt"""
```

### 7.2 Protección de Datos Personales (PII)

```python
class PromptShield:
    """Protección PII en prompts"""
    
    def sanitize(self, text: str) -> SanitizationResult:
        """Detecta y sanitiza información personal"""
        
    def detect_cedula(self, text: str) -> list:
        """Detecta cédulas de identidad"""
        
    def detect_email(self, text: str) -> list:
        """Detecta direcciones de email"""
        
    def detect_phone(self, text: str) -> list:
        """Detecta números de teléfono"""
```

### 7.3 Rate Limiting

| Tipo | Lógica | Acción |
|------|--------|--------|
| Por usuario | Contador por user_id | 429 si excede límite |
| Por endpoint | Contador por endpoint | 429 si excede límite |
| Por empresa | Contador mensual | 402 si excede límite |

### 7.4 CORS

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

---

## 8. Modelos de IA

### 8.1 Modelos Utilizados

| Modelo | Proveedor | Tamaño | Uso |
|--------|-----------|--------|-----|
| Llama 3.3 | Meta | 70B | Generación de respuestas RAG |
| Mistral | Mistral AI | 7B | Fallback, respuestas rápidas |

### 8.2 Selección de Modelo

```python
TASK_MODEL_MAPPING = {
    "gap_analysis": "llama3.3",
    "arco_response": "llama3.3",
    "rat_generation": "llama3.3",
    "recommendations": "llama3.3",
    "quick_query": "mistral",
    "fallback": "mistral",
}

class ModelSelector:
    def select_model(self, task: str) -> str:
        """Selecciona modelo según tipo de tarea"""
        return TASK_MODEL_MAPPING.get(task, "mistral")
```

### 8.3 RAG (Retrieval-Augmented Generation)

```
┌─────────────┐     ┌──────────────────┐     ┌────────────────────┐     ┌──────────┐
│  User       │ ──▶ │  ChromaDB        │ ──▶ │  Context           │ ──▶ │  LLM     │
│  Query      │     │  (Similarity     │     │  + Prompt          │     │  (Llama) │
└─────────────┘     │   Search)        │     └────────────────────┘     └──────────┘
                    └──────────────────┘              │
                                                   ▼
                                            ┌────────────────────┐
                                            │  Prompt Template   │
                                            │  + Retrieved Docs  │
                                            │  + User Question   │
                                            └────────────────────┘
```

### 8.4 Prompt Engineering

```python
GAP_ANALYSIS_PROMPT = """
Eres un experto en la Ley Orgánica de Protección de Datos Personales (LOPDP) de Ecuador.

Contexto normativo:
{context}

Empresa: {company_name}
Sector: {sector}
Tamaño: {employee_count} empleados

Analiza el nivel de cumplimiento considerando:
1. Obligaciones de la LOPDP
2. Reglamento DPD (Resolución SPDP-SPD-2025-0028-R)
3. Gestión de Riesgos (Resolución SPDP-SPD-2025-0003-R)
4. Privacidad desde el Diseño (Resolución SPDP-SPD-2025-0040-R)

Proporciona:
- Score de cumplimiento (0-1)
- Obligaciones incumplidas
- Recomendaciones específicas
- actions prioritarias
"""
```

---

## 9. Flujos de Datos

### 9.1 Flujo de Diagnóstico de Brechas

```mermaid
graph TD
    A[Usuario inicia diagnóstico] --> B[Formulario empresa]
    B --> C[Checklist obligaciones]
    C --> D[Evidencias]
    D --> E[GapAssessor.evaluate]
    E --> F[RiskMatrix.calculate]
    F --> G[MultasCalculator.estimate]
    G --> H[Generar recomendaciones RAG]
    H --> I[Guardar en DB]
    I --> J[Notificar usuario]
    J --> K[Generar PDF]
```

### 9.2 Flujo ARCO-PAL

```mermaid
graph TD
    A[Titular envía solicitud] --> B[Verificar identidad]
    B --> C{¿Identidad válida?}
    C -->|No| D[Solicitar更多信息]
    C -->|Sí| E[Crear solicitud ARCO]
    E --> F[Asignar a responsable]
    F --> G[Generar respuesta IA]
    G --> H[Revisión humana]
    H --> I{¿Aprobada?}
    I -->|No| J[Corregir respuesta]
    J --> G
    I -->|Sí| K[Enviar respuesta]
    K --> L[Notificar titular]
    L --> M[Marcar 15 días]
    M --> N[Alerta si vence]
```

### 9.3 Flujo de Notificaciones

```mermaid
graph TD
    A[Evento del sistema] --> B[NotificationService]
    B --> C{Tipo notificación}
    C -->|Email| D[EmailService.send]
    C -->|In-app| E[Crear notificación DB]
    E --> F[WebSocket推送]
    D --> G[Template email]
    G --> H[SMTP send]
```

---

## 10. Mantenimiento y Escalabilidad

### 10.1 Backups

```bash
# Backup diario de PostgreSQL
0 2 * * * pg_dump -U admin ecuador_data_guard | gzip > /backup/db_$(date +%Y%m%d).sql.gz

# Backup de ChromaDB
0 3 * * * tar -czf /backup/chroma_$(date +%Y%m%d).tar.gz ./data/chroma_db
```

### 10.2 Monitoreo

| Métrica | Umbral | Acción |
|---------|--------|--------|
| CPU usage | > 80% | Escalar horizontalmente |
| Memory usage | > 85% | Revisar memory leaks |
| Disk usage | > 80% | Limpiar logs |
| Response time | > 2s | Optimizar queries |
| Error rate | > 1% | Revisar logs |

### 10.3 Logs

```python
import structlog

logger = structlog.get_logger()

# Logging estructurado
logger.info(
    "user_login",
    user_id=user.id,
    company_id=user.company_id,
    ip=request.client.host,
    user_agent=request.headers.get("user-agent"),
)
```

---

## 11. Anexos

### A.1 Acrónimos

| Acrónimo | Significado |
|----------|-------------|
| LOPDP | Ley Orgánica de Protección de Datos Personales |
| SPDP | Superintendencia de Datos Personales |
| DPD | Delegado de Protección de Datos |
| ARCO | Acceso, Rectificación, Cancelación, Oposición |
| PAL | Portabilidad, Acceso, Limitación |
| RAT | Registro de Actividades de Tratamiento |
| PII | Personally Identifiable Information |
| RAG | Retrieval-Augmented Generation |
| JWT | JSON Web Token |

### A.2 Referencias Normativas

1. **Ley Orgánica de Protección de Datos Personales** - Ecuador
2. **Resolución SPDP-SPD-2025-0003-R** - Gestión de Riesgos
3. **Resolución SPDP-SPD-2025-0028-R** - Reglamento DPD
4. **Resolución SPDP-SPD-2025-0040-R** - Privacidad desde el Diseño

---

**Documento generado automáticamente para Ecuador Data Guard v1.0.0**

*Para soporte técnico, contactar: support@ecuatordataguard.ec*
