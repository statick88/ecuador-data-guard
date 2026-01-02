# Guía de Desarrollo

## Ecuador Data Guard

**Versión:** 1.0.0  
**Última actualización:** Enero 2025

---

## Tabla de Contenidos

1. [Configuración del Entorno de Desarrollo](#configuración-del-entorno-de-desarrollo)
2. [Estructura del Proyecto](#estructura-del-proyecto)
3. [Convenciones de Código](#convenciones-de-código)
4. [Desarrollo Backend](#desarrollo-backend)
5. [Desarrollo Frontend](#desarrollo-frontend)
6. [Testing](#testing)
7. [Debugging](#debugging)
8. [Contribución](#contribución)

---

## 1. Configuración del Entorno de Desarrollo

### 1.1 Requisitos Previos

| Software | Versión | Propósito |
|----------|---------|-----------|
| Python | 3.11+ | Backend |
| Node.js | 20+ | Frontend |
| Git | 2.0+ | Control de versiones |
| Docker | 24+ | Contenedores (opcional) |
| PostgreSQL | 16+ | Base de datos (si no usas Docker) |

### 1.2 Clonar el Repositorio

```bash
# Clonar el repositorio
git clone https://github.com/tu-organizacion/ecuador-data-guard.git
cd ecuador-data-guard
```

### 1.3 Configuración del Backend

```bash
# Navegar al directorio backend
cd backend

# Crear entorno virtual
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
# o: .\venv\Scripts\activate  # Windows

# Actualizar pip
pip install --upgrade pip

# Instalar dependencias
pip install -r requirements.txt

# Instalar dependencias de desarrollo
pip install -r requirements-dev.txt
```

### 1.4 Configuración del Frontend

```bash
# Navegar al directorio frontend
cd frontend

# Instalar dependencias
npm install

# Instalar dependencias de desarrollo
npm install --save-dev jest @types/jest ts-jest @testing-library/react
```

### 1.5 Variables de Entorno

```bash
# Backend - Copiar ejemplo
cp backend/.env.example backend/.env

# Frontend - Crear archivo local
echo "NEXT_PUBLIC_API_URL=http://localhost:8000" > frontend/.env.local
```

### 1.6 Iniciar Servicios (Docker - Recomendado)

```bash
# Iniciar solo servicios de infraestructura
docker-compose up -d postgres redis ollama

# Verificar que funcionan
docker-compose ps
```

---

## 2. Estructura del Proyecto

### 2.1 Directorio Raíz

```
ecuador-data-guard/
├── backend/                 # API FastAPI
├── frontend/                # Next.js App
├── docs/                    # Documentación
├── docker-compose.yml       # Desarrollo
├── docker-compose.prod.yml  # Producción
├── .env.example             # Variables de entorno ejemplo
└── README.md                # Documentación principal
```

### 2.2 Estructura Backend

```
backend/
├── api/                     # Capa de presentación
│   ├── main.py             # Aplicación FastAPI
│   ├── deps.py             # Dependencias globales
│   ├── middleware/         # Middleware (rate_limiter)
│   └── routers/            # Controladores
│       ├── auth.py
│       ├── gap_analysis.py
│       ├── arco.py
│       ├── rat.py
│       ├── notifications.py
│       └── admin.py
├── auth/                    # Núcleo de autenticación
│   ├── auth_handler.py
│   ├── dependencies.py
│   └── role_manager.py
├── core/                    # Servicios transversales
│   ├── prompt_shield.py
│   ├── model_selector.py
│   └── vector_store.py
├── database/               # Persistencia
│   ├── models/            # Modelos SQLAlchemy
│   └── schemas/           # Esquemas Pydantic
├── modules/                # Casos de uso
│   ├── gap_analysis/
│   ├── arco_pal/
│   ├── rat_registry/
│   ├── notifications/
│   └── normative_fetcher/
├── config/                 # Configuración
│   ├── settings.py
│   ├── chroma_config.py
│   └── logging_config.py
├── tests/                  # Tests
│   ├── unit/
│   ├── integration/
│   └── fixtures/
└── alembic/               # Migraciones
```

### 2.3 Estructura Frontend

```
frontend/
├── src/
│   ├── app/               # Next.js App Router
│   │   ├── layout.tsx
│   │   ├── page.tsx
│   │   └── auth/
│   │       └── login/
│   │           └── page.tsx
│   │   └── dashboard/
│   │       ├── layout.tsx
│   │       └── gap-analysis/
│   │           └── page.tsx
│   ├── components/        # Componentes React
│   │   ├── ui/           # Componentes base (shadcn/ui)
│   │   └── layout/       # Componentes de layout
│   ├── lib/              # Utilidades
│   │   └── utils.ts
│   ├── types/            # Tipos TypeScript
│   │   └── index.ts
│   ├── services/         # Servicios
│   │   └── api.ts
│   └── store/            # Estado (Zustand)
│       ├── authStore.ts
│       └── notificationStore.ts
├── tests/                # Tests
│   ├── unit/
│   ├── components/
│   └── e2e/
├── package.json
└── tailwind.config.ts
```

---

## 3. Convenciones de Código

### 3.1 Convenciones Python (Backend)

| Aspecto | Convención | Ejemplo |
|---------|------------|---------|
| **Nombrado** | snake_case | `calculate_penalty()` |
| **Clases** | PascalCase | `GapAssessor` |
| **Constantes** | UPPER_SNAKE_CASE | `MAX_RETRY_COUNT` |
| **Archivos** | snake_case | `auth_handler.py` |
| **Líneas** | Max 100 caracteres | - |
| **Docstrings** | Google style | """Description""" |

**Ejemplo de función:**

```python
def calculate_penalty(
    annual_revenue: float,
    violation_count: int,
    severity: str
) -> dict:
    """
    Calcula la multa potencial según la LOPDP.
    
    Args:
        annual_revenue: Ingresos anuales de la empresa
        violation_count: Número de incumplimientos
        severity: Nivel de gravedad (LEVE, GRAVE, MUY_GRAVE)
    
    Returns:
        Dict con detalles del cálculo de multa
    
    Raises:
        ValueError: Si los parámetros son inválidos
    """
    if annual_revenue < 0:
        raise ValueError("Los ingresos no pueden ser negativos")
    
    # Implementación...
    return {
        "estimated_penalty": 15000.0,
        "max_penalty": 50000.0
    }
```

### 3.2 Convenciones TypeScript (Frontend)

| Aspecto | Convención | Ejemplo |
|---------|------------|---------|
| **Variables/funciones** | camelCase | `calculatePenalty()` |
| **Clases/Componentes** | PascalCase | `GapAnalysisPage` |
| **Constantes** | UPPER_SNAKE_CASE | `MAX_RETRY_COUNT` |
| **Archivos** | kebab-case | `gap-analysis-page.tsx` |
| **Interfaces** | PascalCase | `GapAnalysisResult` |
| **Tipos** | PascalCase | `UserRole` |

**Ejemplo de componente:**

```typescript
interface ButtonProps {
  variant?: 'primary' | 'secondary' | 'danger';
  size?: 'sm' | 'md' | 'lg';
  disabled?: boolean;
  onClick?: () => void;
  children: React.ReactNode;
}

export function Button({
  variant = 'primary',
  size = 'md',
  disabled = false,
  onClick,
  children
}: ButtonProps) {
  const baseClass = 'btn';
  const variantClass = `btn-${variant}`;
  const sizeClass = `btn-${size}`;
  
  return (
    <button
      className={`${baseClass} ${variantClass} ${sizeClass}`}
      disabled={disabled}
      onClick={onClick}
    >
      {children}
    </button>
  );
}
```

### 3.3 Convenciones Git

| Tipo | Prefijo | Ejemplo |
|------|---------|---------|
| Nueva feature | `feat:` | `feat: agregar módulo ARCO` |
| Bug fix | `fix:` | `fix: corregir cálculo de multa` |
| Documentación | `docs:` | `docs: actualizar README` |
| Tests | `test:` | `test: agregar tests unitarios` |
| Refactor | `refactor:` | `refactor: simplificar rate limiter` |
| Configuración | `chore:` | `chore: actualizar dependencias` |

**Commits:**

```
feat(auth): agregar autenticación JWT con refresh tokens

- Implementar generación de access tokens de 30 minutos
- Agregar refresh tokens con rotación
- Crear endpoint de logout
- Agregar tests unitarios

Closes #123
```

---

## 4. Desarrollo Backend

### 4.1 Añadir un Nuevo Endpoint

**1. Crear el endpoint en el router:**

```python
# api/routers/example.py
from fastapi import APIRouter, Depends, HTTPException
from typing import List

router = APIRouter()

@router.get("/items", response_model=List[dict])
async def list_items():
    """Lista todos los items."""
    return [{"id": 1, "name": "Item 1"}]
```

**2. Registrar el router en main.py:**

```python
# api/main.py
from .routers import example_router

app.include_router(example_router, prefix="/api/example")
```

### 4.2 Añadir un Nuevo Módulo de Negocio

**1. Crear estructura:**

```
modules/
└── new_module/
    ├── __init__.py
    ├── new_handler.py
    └── new_validator.py
```

**2. Implementar el handler:**

```python
# modules/new_module/new_handler.py
from dataclasses import dataclass
from typing import Optional

@dataclass
class NewModuleResult:
    success: bool
    data: Optional[dict]
    error: Optional[str]

class NewModuleHandler:
    """Handler para el nuevo módulo."""
    
    def process(self, input_data: dict) -> NewModuleResult:
        """Procesa la solicitud."""
        # Implementación...
        return NewModuleResult(success=True, data={}, error=None)
```

### 4.3 Crear Migraciones

```bash
# Generar migración automática
alembic revision --autogenerate -m "descripcion"

# Aplicar migraciones
alembic upgrade head

# Revertir última migración
alembic downgrade -1
```

### 4.4 Ejecutar el Backend

```bash
# Modo desarrollo con reload automático
cd backend
uvicorn api.main:app --reload --host 0.0.0.0 --port 8000

# Ver documentación Swagger
# http://localhost:8000/docs
```

---

## 5. Desarrollo Frontend

### 5.1 Añadir una Nueva Página

**1. Crear el archivo de página:**

```typescript
// app/dashboard/new-feature/page.tsx
'use client';

import { useState, useEffect } from 'react';
import { Card } from '@/components/ui/Card';
import { Button } from '@/components/ui/Button';

export default function NewFeaturePage() {
  const [data, setData] = useState(null);
  
  useEffect(() => {
    // Cargar datos
    fetch('/api/feature')
      .then(res => res.json())
      .then(setData);
  }, []);
  
  return (
    <div className="container mx-auto p-6">
      <h1 className="text-2xl font-bold mb-6">Nueva Funcionalidad</h1>
      
      <Card className="p-6">
        {data ? (
          <pre>{JSON.stringify(data, null, 2)}</pre>
        ) : (
          <p>Cargando...</p>
        )}
      </Card>
    </div>
  );
}
```

### 5.2 Añadir un Nuevo Componente

**1. Crear el componente:**

```typescript
// components/ui/NewComponent.tsx
import * as React from 'react';
import { cn } from '@/lib/utils';

interface NewComponentProps extends React.HTMLAttributes<HTMLDivElement> {
  variant?: 'default' | 'outline';
}

export function NewComponent({
  className,
  variant = 'default',
  ...props
}: NewComponentProps) {
  return (
    <div
      className={cn(
        'new-component',
        variant === 'outline' && 'border-2',
        className
      )}
      {...props}
    />
  );
}
```

**2. Exportar desde el índice:**

```typescript
// components/ui/index.ts
export { NewComponent } from './NewComponent';
```

### 5.3 Añadir un Nuevo Endpoint de API

**1. Crear función en el servicio:**

```typescript
// services/api.ts
import axios from 'axios';

const api = axios.create({
  baseURL: process.env.NEXT_PUBLIC_API_URL,
});

export const featureApi = {
  async getFeature(id: string) {
    const response = await api.get(`/feature/${id}`);
    return response.data;
  },
  
  async createFeature(data: FeatureData) {
    const response = await api.post('/feature', data);
    return response.data;
  },
};
```

### 5.4 Añadir un Nuevo Store

```typescript
// store/featureStore.ts
import { create } from 'zustand';

interface FeatureState {
  items: Feature[];
  isLoading: boolean;
  fetchItems: () => Promise<void>;
}

export const useFeatureStore = create<FeatureState>((set) => ({
  items: [],
  isLoading: false,
  
  fetchItems: async () => {
    set({ isLoading: true });
    try {
      const response = await featureApi.getAll();
      set({ items: response.data });
    } finally {
      set({ isLoading: false });
    }
  },
}));
```

### 5.5 Ejecutar el Frontend

```bash
# Modo desarrollo con hot reload
cd frontend
npm run dev

# Ver aplicación
# http://localhost:3000

# Ver análisis de bundle
npm run build -- --analyze
```

---

## 6. Testing

### 6.1 Testing Backend (pytest)

```bash
# Ejecutar todos los tests
cd backend
pytest tests/ -v

# Ejecutar tests de un módulo específico
pytest tests/unit/test_gap_analysis.py -v

# Ejecutar con cobertura
pytest tests/ --cov=. --cov-report=html

# Generar reporte de cobertura
open htmlcov/index.html
```

**Ejemplo de test:**

```python
# tests/unit/test_gap_analysis.py
import pytest
from modules.gap_analysis.gap_assessor import GapAssessor

@pytest.fixture
def assessor():
    return GapAssessor()

@pytest.mark.asyncio
async def test_evaluate_obligations(assessor):
    # Arrange
    checklist = {
        "DPD_REGISTRADO": True,
        "RAT_COMPLETO": False,
    }
    
    # Act
    result = await assessor.evaluate_obligations(checklist)
    
    # Assert
    assert result.success is True
    assert result.data["overall_score"] > 0
    assert "obligations" in result.data
```

### 6.2 Testing Frontend (Jest)

```bash
# Ejecutar todos los tests
cd frontend
npm test

# Ejecutar con cobertura
npm test -- --coverage

# Ejecutar un archivo específico
npm test -- utils.test.ts

# Modo watch
npm test -- --watch
```

**Ejemplo de test:**

```typescript
// tests/unit/utils.test.ts
import { formatCurrency } from '@/lib/utils';

describe('formatCurrency', () => {
  it('should format positive numbers as USD', () => {
    const result = formatCurrency(1500);
    expect(result).toContain('1');
    expect(result).toContain('500');
    expect(result).toContain('$');
  });
  
  it('should handle zero', () => {
    const result = formatCurrency(0);
    expect(result).toContain('0');
  });
});
```

### 6.3 Testing E2E (Playwright)

```bash
# Instalar Playwright
npx playwright install

# Ejecutar tests E2E
npx playwright test

# Ver reporte HTML
npx playwright show-report
```

### 6.4 Configuración de Testing

**pytest.ini:**

```ini
[pytest]
testpaths = tests
python_files = test_*.py
python_classes = Test*
python_functions = test_*
asyncio_mode = auto
addopts = -v --tb=short --cov=backend --cov-report=html
```

**jest.config.js:**

```javascript
module.exports = {
  testEnvironment: 'jsdom',
  collectCoverage: true,
  coverageDirectory: 'coverage',
  coverageThreshold: {
    global: {
      branches: 70,
      functions: 70,
      lines: 70,
    },
  },
  setupFilesAfterEnv: ['<rootDir>/tests/setup.ts'],
};
```

---

## 7. Debugging

### 7.1 Debugging Backend

**Usar logging estructurado:**

```python
import structlog

logger = structlog.get_logger()

def process_data(data: dict):
    logger.info(
        "processing_data",
        data_id=data.get("id"),
        user_id=data.get("user_id")
    )
    # ...
    logger.error("processing_failed", error=str(e))
```

**Debugging con breakpoint:**

```python
def complex_function():
    result = calculate_something()
    # Usar breakpoint() para debugging interactivo
    breakpoint()
    return result
```

### 7.2 Debugging Frontend

**React DevTools:**

```bash
# Instalar extensión del navegador
# Chrome: React Developer Tools
# Firefox: React Developer Tools
```

**Console logging:**

```typescript
// Usar console.log con formato
console.log('[Feature] Loading data:', data);

// Usar table para arrays
console.table(items);

// Usar group para organizar logs
console.group('Feature');
console.log('Step 1:', step1);
console.log('Step 2:', step2);
console.groupEnd();
```

### 7.3 Debugging de API

```bash
# Usar curl para probar endpoints
curl -X POST http://localhost:8000/api/gap-analyses \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <token>" \
  -d '{"company_id": "test"}'

# Ver respuesta detallada
curl -v http://localhost:8000/health
```

---

## 8. Contribución

### 8.1 Flujo de Contribución

1. **Fork** el repositorio
2. Crea una **rama** para tu feature (`feature/nueva-funcionalidad`)
3. **Desarrolla** y escribe tests
4. Asegúrate que **todos los tests pasen**
5. **Commitea** con mensajes descriptivos
6. **Push** a tu fork
7. Crea un **Pull Request**

### 8.2 Requisitos para Pull Request

- [ ] Código pasa todos los tests
- [ ] Cobertura de tests > 70%
- [ ] Documentación actualizada
- [ ] Linting sin errores
- [ ] Commits descriptivos

### 8.3 Revisión de Código

El PR será revisado considerando:

- Correctitud del código
- following de convenciones
- Performance y seguridad
- Testabilidad
- Documentación

---

## 9. Recursos Adicionales

### 9.1 Documentación de Referencias

| Tema | Enlace |
|------|--------|
| FastAPI | https://fastapi.tiangolo.com/ |
| SQLAlchemy | https://docs.sqlalchemy.org/ |
| Pydantic | https://docs.pydantic.dev/ |
| Next.js | https://nextjs.org/docs |
| React | https://react.dev/ |
| TypeScript | https://www.typescriptlang.org/docs/ |
| Tailwind CSS | https://tailwindcss.com/docs |
| Zustand | https://docs.pmnd.rs/zustand/ |

### 9.2 Herramientas Recomendadas

| Herrámica | Propósito |
|-----------|-----------|
| VS Code | Editor principal |
| Docker Desktop | Contenedores locales |
| Postman | Testing de API |
| pgAdmin | Gestión PostgreSQL |
| DBeaver | Cliente DB universal |
| TablePlus | Cliente DB visual |

---

**Guía de desarrollo completada.**

*Para contribuir, crear un fork del repositorio y enviar un Pull Request.*
