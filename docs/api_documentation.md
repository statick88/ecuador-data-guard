# Documentación de API REST

## Ecuador Data Guard API

**Versión:** 1.0.0  
**Base URL:** `http://localhost:8000`  
**Documentación:** `http://localhost:8000/docs` (Swagger UI)  
**Redoc:** `http://localhost:8000/redoc`

---

## Tabla de Contenidos

1. [Autenticación](#autenticación)
2. [Diagnóstico de Brechas](#diagnóstico-de-brechas)
3. [ARCO-PAL](#arco-pal)
4. [Registros RAT](#registros-rat)
5. [Notificaciones](#notificaciones)
6. [Administración](#administración)
7. [Salud del Sistema](#salud-del-sistema)

---

## Autenticación

### Endpoints de Autenticación

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| POST | `/api/auth/register` | Registrar nueva empresa y usuario |
| POST | `/api/auth/login` | Iniciar sesión |
| POST | `/api/auth/refresh` | Renovar access token |
| POST | `/api/auth/logout` | Cerrar sesión |
| GET | `/api/auth/me` | Obtener perfil actual |
| POST | `/api/auth/dpd/certificate` | Subir certificado DPD |
| GET | `/api/auth/dpd/certificates` | Listar certificados DPD |

---

### POST /api/auth/register

Registra una nueva empresa y usuario administrador.

**Request Body:**

```json
{
  "email": "admin@empresa.com",
  "password": "SecurePassword123!",
  "company_name": "Empresa Ejemplo S.A.",
  "company_type": "PYME",
  "employee_count": 50,
  "data_subjects_count": 500,
  "annual_revenue": 1000000.0,
  "sector": "Tecnología",
  "ruc": "1234567890001"
}
```

**Response (201 Created):**

```json
{
  "success": true,
  "message": "Usuario registrado exitosamente",
  "data": {
    "user_id": "usr_123456",
    "email": "admin@empresa.com",
    "role": "EMPRESA_ADMIN",
    "company_id": "cmp_789012",
    "company_name": "Empresa Ejemplo S.A."
  }
}
```

**Códigos de Error:**

| Código | Descripción |
|--------|-------------|
| 400 | Email ya registrado |
| 400 | RUC ya registrado |
| 422 | Error de validación |

---

### POST /api/auth/login

Inicia sesión y devuelve tokens JWT.

**Request Body:**

```json
{
  "email": "admin@empresa.com",
  "password": "SecurePassword123!"
}
```

**Response (200 OK):**

```json
{
  "success": true,
  "access_token": "eyJhbGciOiJIUzI1NiIs...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIs...",
  "token_type": "bearer",
  "expires_in": 1800,
  "user": {
    "id": "usr_123456",
    "email": "admin@empresa.com",
    "role": "EMPRESA_ADMIN",
    "company_id": "cmp_789012"
  }
}
```

**Códigos de Error:**

| Código | Descripción |
|--------|-------------|
| 401 | Credenciales inválidas |
| 422 | Error de validación |

---

### POST /api/auth/refresh

Renueva el access token usando el refresh token.

**Request Body:**

```json
{
  "refresh_token": "eyJhbGciOiJIUzI1NiIs..."
}
```

**Response (200 OK):**

```json
{
  "success": true,
  "access_token": "eyJhbGciOiJIUzI1NiIs...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIs...",
  "token_type": "bearer",
  "expires_in": 1800
}
```

---

### POST /api/auth/logout

Cierra la sesión actual.

**Headers:**

```
Authorization: Bearer <access_token>
```

**Response (200 OK):**

```json
{
  "success": true,
  "message": "Sesión cerrada correctamente"
}
```

---

### POST /api/auth/dpd/certificate

Sube un certificado DPD para la empresa.

**Headers:**

```
Authorization: Bearer <access_token>
Content-Type: multipart/form-data
```

**Request (multipart/form-data):**

| Campo | Tipo | Descripción |
|-------|------|-------------|
| file | File | Certificado PDF/PNG/JPG (max 5MB) |
| registration_number | String | Número de registro SPDP |
| expiration_date | String | Fecha de expiración (YYYY-MM-DD) |

**Response (201 Created):**

```json
{
  "success": true,
  "message": "Certificado DPD subido correctamente",
  "data": {
    "certificate_id": "cert_123456",
    "registration_number": "SPDP-2025-001234",
    "status": "pending",
    "uploaded_at": "2025-01-15T10:30:00Z",
    "expiration_date": "2026-01-15"
  }
}
```

---

## Diagnóstico de Brechas

### Endpoints de Diagnóstico

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| POST | `/api/gap-analyses` | Crear nuevo diagnóstico |
| GET | `/api/gap-analyses` | Listar diagnósticos |
| GET | `/api/gap-analyses/{id}` | Obtener diagnóstico por ID |
| DELETE | `/api/gap-analyses/{id}` | Eliminar diagnóstico |
| GET | `/api/gap-analyses/{id}/report/pdf` | Descargar PDF |
| GET | `/api/gap-analyses/{id}/risk-matrix` | Obtener matriz de riesgos |
| POST | `/api/gap-analyses/penalties/calculate` | Calcular multas |
| POST | `/api/gap-analyses/quick-check` | Chequeo rápido |

---

### POST /api/gap-analyses

Crea un nuevo diagnóstico de cumplimiento LOPDP.

**Headers:**

```
Authorization: Bearer <access_token>
Content-Type: application/json
```

**Request Body:**

```json
{
  "company_name": "Empresa Ejemplo S.A.",
  "company_type": "PYME",
  "employee_count": 50,
  "data_subjects_count": 500,
  "annual_revenue": 1000000.0,
  "processing_activities": ["clientes", "empleados", "proveedores"],
  "has_dpd_registered": true,
  "has_rat_complete": false,
  "has_privacy_policy": true,
  "has_consent_mechanism": true,
  "has_security_measures": true,
  "has_breach_notification": false,
  "has_data_portability": false,
  "has_cookies_consent": true,
  "has_information_notice": true,
  "has_duty_secrecy": true,
  "international_transfers": false,
  "sensitive_data_processing": false,
  "obligations_checklist": {
    "DPD_REGISTRADO": true,
    "RAT_COMPLETO": false,
    "ARCO_15_DIAS": true,
    "NOTIFICACION_BRECHAS": false,
    "POLITICA_PRIVACIDAD": true,
    "CONSENTIMIENTO_VERIFICABLE": true,
    "MEDIDAS_SEGURIDAD": true,
    "DEBER_SECRETO": true,
    "PORTABILIDAD_DATOS": false,
    "COOKIES_CONSENTIMIENTO": true
  }
}
```

**Response (201 Created):**

```json
{
  "success": true,
  "message": "Diagnóstico creado correctamente",
  "data": {
    "analysis_id": "gap_123456",
    "status": "completed",
    "overall_score": 0.72,
    "overall_level": "good",
    "total_obligations": 15,
    "compliant_count": 8,
    "partial_count": 4,
    "non_compliant_count": 3,
    "estimated_penalty_risk": 15000.0,
    "estimated_penalty_max": 50000.0,
    "compliance_trajectory": "MEJORANDO",
    "critical_findings": [
      {
        "level": "CRÍTICO",
        "finding": "DPD no registrado ante SPDP",
        "recommendation": "Registrar DPD antes del 31/12/2025"
      }
    ],
    "priority_actions": [
      "[1] Registrar DPD antes del 31/12/2025",
      "[2] Completar el Registro de Actividades de Tratamiento (RAT)",
      "[3] Implementar sistema de notificación de brechas"
    ],
    "recommendations": [
      "Contratar o designar un Delegado de Protección de Datos (DPD)",
      "Completar el Registro de Actividades de Tratamiento",
      "Implementar política de privacidad detallada",
      "Establecer procedimientos para gestión de brechas"
    ],
    "next_review_date": "2025-04-15",
    "analyzed_at": "2025-01-15T10:30:00Z"
  }
}
```

---

### GET /api/gap-analyses

Lista los diagnósticos de la empresa.

**Headers:**

```
Authorization: Bearer <access_token>
```

**Query Parameters:**

| Parámetro | Tipo | Descripción |
|-----------|------|-------------|
| page | int | Página (default: 1) |
| limit | int | Items por página (default: 20) |
| sort_by | string | Campo de ordenamiento |
| sort_order | string | asc o desc |
| level | string | Filtrar por nivel |

**Response (200 OK):**

```json
{
  "success": true,
  "data": {
    "analyses": [
      {
        "analysis_id": "gap_123456",
        "company_id": "cmp_789012",
        "overall_score": 0.72,
        "overall_level": "good",
        "total_obligations": 15,
        "compliant_count": 8,
        "non_compliant_count": 3,
        "created_at": "2025-01-15T10:30:00Z"
      }
    ],
    "pagination": {
      "page": 1,
      "limit": 20,
      "total": 5,
      "total_pages": 1
    }
  }
}
```

---

### GET /api/gap-analyses/{id}/risk-matrix

Obtiene la matriz de riesgos SPDP.

**Headers:**

```
Authorization: Bearer <access_token>
```

**Response (200 OK):**

```json
{
  "success": true,
  "data": {
    "risk_score": 45,
    "risk_level": "MEDIO",
    "risk_factors": [
      {
        "factor": "Volumetría de datos",
        "description": "Cantidad de datos personales procesados",
        "score": 30,
        "level": "BAJO",
        "mitigation": "Implementar clasificación de datos"
      },
      {
        "factor": "Sensibilidad",
        "description": "Porcentaje de datos sensibles",
        "score": 60,
        "level": "MEDIO",
        "mitigation": "Reforzar medidas de seguridad para datos sensibles"
      },
      {
        "factor": "Transparencia",
        "description": "Nivel de información proporcionada a titulares",
        "score": 45,
        "level": "MEDIO",
        "mitigation": "Actualizar política de privacidad"
      }
    ],
    "risk_matrix": {
      "likelihood": "MEDIA",
      "impact": "MEDIO",
      "risk_level": "MEDIO",
      "cells": {
        "1,1": "MINIMO", "1,2": "MINIMO", "1,3": "BAJO",
        "2,1": "MINIMO", "2,2": "MEDIO", "2,3": "ALTO",
        "3,1": "BAJO", "3,2": "ALTO", "3,3": "CRITICO"
      }
    },
    "generated_at": "2025-01-15T10:30:00Z"
  }
}
```

---

### POST /api/gap-analyses/penalties/calculate

Calcula las multas potenciales según la LOPDP.

**Headers:**

```
Authorization: Bearer <access_token>
Content-Type: application/json
```

**Request Body:**

```json
{
  "company_id": "cmp_789012",
  "annual_revenue": 1000000.0,
  "non_compliant_count": 3,
  "severity": "GRAVE"
}
```

**Response (200 OK):**

```json
{
  "success": true,
  "data": {
    "estimated_penalty": 15000.0,
    "max_penalty": 50000.0,
    "min_penalty": 5000.0,
    "calculation_factors": {
      "volume_negocio": 1000000.0,
      "percentage": 0.015,
      "severity_multiplier": 1.0,
      "duration_days": 30,
      "cooperation": true
    },
    "breakdown": {
      "base_penalty": 10000.0,
      "severity_increase": 5000.0,
      "total": 15000.0
    },
    "offense_category": "GRAVE",
    "recommendations": [
      "Realizar diagnóstico completo de cumplimiento",
      "Implementar medidas correctivas en 30 días",
      "Contactar a la SPDP para informar medidas"
    ]
  }
}
```

---

## ARCO-PAL

### Endpoints ARCO-PAL

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| POST | `/api/arco/requests` | Crear solicitud ARCO |
| GET | `/api/arco/requests` | Listar solicitudes |
| GET | `/api/arco/requests/{id}` | Obtener solicitud |
| POST | `/api/arco/requests/{id}/respond` | Responder solicitud |
| POST | `/api/arco/requests/{id}/verify-identity` | Verificar identidad |
| GET | `/api/arco/requests/{id}/deadline` | Verificar plazo 15 días |
| GET | `/api/arco/requests/{id}/response/pdf` | Descargar respuesta PDF |

---

### POST /api/arco/requests

Crea una nueva solicitud ARCO-PAL.

**Headers:**

```
Authorization: Bearer <access_token>
Content-Type: application/json
```

**Request Body:**

```json
{
  "right": "ACCESS",
  "titular_name": "Carlos López",
  "titular_email": "carlos@example.com",
  "titular_document_type": "CEDULA",
  "titular_document_number": "1234567890",
  "request_details": {
    "data_categories": ["nombre", "email", "teléfono", "dirección"],
    "purpose": "Verificar datos personales",
    "additional_info": "Solicito copia de todos mis datos personales"
  }
}
```

**Response (201 Created):**

```json
{
  "success": true,
  "message": "Solicitud ARCO creada correctamente",
  "data": {
    "request_id": "arco_123456",
    "status": "pending",
    "right": "ACCESS",
    "submission_date": "2025-01-15T10:30:00Z",
    "response_deadline": "2025-01-30T23:59:59Z",
    "days_remaining": 15,
    "urgency_level": "NORMAL",
    "titular": {
      "name": "Carlos López",
      "email": "carlos@example.com",
      "document_type": "CEDULA"
    }
  }
}
```

---

### POST /api/arco/requests/{id}/respond

Responde a una solicitud ARCO-PAL.

**Headers:**

```
Authorization: Bearer <access_token>
Content-Type: application/json
```

**Request Body:**

```json
{
  "response_action": "approve",
  "response_data": {
    "access_data": {
      "data_categories": ["nombre", "email", "teléfono", "dirección"],
      "data_details": {
        "nombre": "Carlos López",
        "email": "carlos@example.com",
        "teléfono": "+593 99 123 4567",
        "dirección": "Av. Amazonas y NNUU, Quito"
      },
      "data_sources": ["Sistema CRM", "Base de datos clientes"],
      "processing_purpose": "Gestión de cliente",
      "legal_basis": "CONTRACT"
    }
  },
  "additional_notes": "Datos verificados a fecha 15/01/2025"
}
```

**Response (200 OK):**

```json
{
  "success": true,
  "message": "Respuesta enviada correctamente",
  "data": {
    "request_id": "arco_123456",
    "status": "completed",
    "response_action": "approve",
    "response_sent_at": "2025-01-20T14:00:00Z",
    "email_sent": true,
    "pdf_generated": true,
    "pdf_url": "/api/arco/requests/arco_123456/response/pdf"
  }
}
```

---

### GET /api/arco/requests/{id}/deadline

Verifica el plazo de 15 días para responder.

**Headers:**

```
Authorization: Bearer <access_token>
```

**Response (200 OK):**

```json
{
  "success": true,
  "data": {
    "request_id": "arco_123456",
    "submission_date": "2025-01-15T10:30:00Z",
    "response_deadline": "2025-01-30T23:59:59Z",
    "days_remaining": 10,
    "hours_remaining": 240,
    "is_overdue": false,
    "urgency_level": "MEDIUM",
    "is_extendable": false,
    "extension_days": 0
  }
}
```

---

## Registros RAT

### Endpoints RAT

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| POST | `/api/rat/registries` | Crear registro RAT |
| GET | `/api/rat/registries` | Listar registros |
| GET | `/api/rat/registries/{id}` | Obtener registro |
| PUT | `/api/rat/registries/{id}` | Actualizar registro |
| DELETE | `/api/rat/registries/{id}` | Eliminar registro |
| POST | `/api/rat/registries/{id}/validate` | Validar completitud |
| GET | `/api/rat/registries/{id}/pdf` | Descargar PDF |
| GET | `/api/rat/templates` | Obtener templates |

---

### POST /api/rat/registries

Crea un nuevo registro de actividades de tratamiento.

**Headers:**

```
Authorization: Bearer <access_token>
Content-Type: application/json
```

**Request Body:**

```json
{
  "company_id": "cmp_789012",
  "activities": [
    {
      "name": "Gestión de Clientes",
      "purpose": "Mantener relación comercial y procesar pedidos",
      "data_categories": ["nombre", "email", "teléfono", "dirección", "historial_compras"],
      "legal_basis": "CONTRACT",
      "data_subjects": ["clientes", "prospectos"],
      "recipients": ["departamento_ventas", "departamento_contabilidad"],
      "international_transfers": false,
      "retention_period": "5 años",
      "security_measures": ["encriptación", "control_acceso", "backup"],
      "sensitive_data": false
    },
    {
      "name": "Gestión de Empleados",
      "purpose": "Administración de recursos humanos",
      "data_categories": ["nombre", "email", "teléfono", "dirección", "datos_bancarios", "información_tributaria"],
      "legal_basis": "LEGAL",
      "data_subjects": ["empleados", "candidatos"],
      "recipients": ["rrhh", "contabilidad"],
      "international_transfers": false,
      "retention_period": "10 años",
      "security_measures": ["encriptación", "control_acceso"],
      "sensitive_data": true
    }
  ]
}
```

**Response (201 Created):**

```json
{
  "success": true,
  "message": "Registro RAT creado correctamente",
  "data": {
    "registry_id": "rat_123456",
    "status": "draft",
    "company_name": "Empresa Ejemplo S.A.",
    "activities_count": 2,
    "total_subjects_affected": 8,
    "total_data_categories": 8,
    "has_international_transfers": false,
    "has_sensitive_data_processing": true,
    "completeness_score": 0.85,
    "missing_fields": [
      {
        "activity": "Gestión de Clientes",
        "field": "transfer_countries",
        "message": "Países de transferencia no especificados"
      }
    ],
    "created_at": "2025-01-15T10:30:00Z"
  }
}
```

---

### POST /api/rat/registries/{id}/validate

Valida la completitud del registro RAT.

**Headers:**

```
Authorization: Bearer <access_token>
```

**Response (200 OK):**

```json
{
  "success": true,
  "data": {
    "is_valid": true,
    "completeness_score": 0.92,
    "missing_fields": [],
    "validation_warnings": [
      {
        "type": "SENSITIVE_DATA",
        "activity": "Gestión de Empleados",
        "message": "Se detectan datos sensibles. Verificar medidas adicionales."
      }
    ],
    "recommendations": [
      "Agregar países de destino para transferencias internacionales",
      "Documentar procedimientos de ejercicio de derechos ARCO"
    ],
    "validated_at": "2025-01-15T10:30:00Z"
  }
}
```

---

## Notificaciones

### Endpoints de Notificaciones

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| GET | `/api/notifications` | Listar notificaciones |
| GET | `/api/notifications/{id}` | Obtener notificación |
| PUT | `/api/notifications/{id}/read` | Marcar como leída |
| PUT | `/api/notifications/read-all` | Marcar todas como leídas |
| GET | `/api/notifications/preferences` | Obtener preferencias |
| PUT | `/api/notifications/preferences` | Actualizar preferencias |
| GET | `/api/notifications/reminder-rules` | Reglas de recordatorio |
| POST | `/api/notifications/reminder-rules` | Crear regla |

---

### GET /api/notifications

Lista las notificaciones del usuario.

**Headers:**

```
Authorization: Bearer <access_token>
```

**Query Parameters:**

| Parámetro | Tipo | Descripción |
|-----------|------|-------------|
| page | int | Página (default: 1) |
| limit | int | Items por página (default: 20) |
| type | string | Filtrar por tipo |
| is_read | boolean | Filtrar por estado |

**Response (200 OK):**

```json
{
  "success": true,
  "data": {
    "notifications": [
      {
        "id": "notif_123456",
        "type": "deadline_reminder",
        "title": "Recordatorio: Solicitud ARCO pendiente",
        "message": "Tiene 7 días para responder a la solicitud de Carlos López.",
        "priority": "ALTA",
        "is_read": false,
        "created_at": "2025-01-15T10:30:00Z",
        "metadata": {
          "request_id": "arco_123456",
          "days_remaining": 7
        }
      },
      {
        "id": "notif_123457",
        "type": "gap_completed",
        "title": "Diagnóstico completado",
        "message": "Su diagnóstico de cumplimiento ha sido completado.",
        "priority": "NORMAL",
        "is_read": true,
        "created_at": "2025-01-14T15:00:00Z",
        "metadata": {
          "analysis_id": "gap_123456",
          "score": 0.72
        }
      }
    ],
    "pagination": {
      "page": 1,
      "limit": 20,
      "total": 5,
      "unread_count": 2
    }
  }
}
```

---

### PUT /api/notifications/preferences

Actualiza las preferencias de notificación.

**Headers:**

```
Authorization: Bearer <access_token>
Content-Type: application/json
```

**Request Body:**

```json
{
  "email_notifications": true,
  "deadline_reminders": true,
  "reminder_days_before": [30, 15, 7, 3, 1],
  "weekly_digest": true,
  "monthly_report": true,
  "notification_channels": ["email", "in_app"],
  "quiet_hours": {
    "enabled": true,
    "start": "22:00",
    "end": "08:00"
  }
}
```

**Response (200 OK):**

```json
{
  "success": true,
  "message": "Preferencias actualizadas correctamente",
  "data": {
    "email_notifications": true,
    "deadline_reminders": true,
    "reminder_days_before": [30, 15, 7, 3, 1],
    "weekly_digest": true,
    "monthly_report": true,
    "updated_at": "2025-01-15T10:30:00Z"
  }
}
```

---

## Administración

### Endpoints de Administración

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| GET | `/api/admin/users` | Listar usuarios |
| GET | `/api/admin/users/{id}` | Obtener usuario |
| PUT | `/api/admin/users/{id}/role` | Actualizar rol |
| POST | `/api/admin/users/{id}/activate` | Activar usuario |
| POST | `/api/admin/users/{id}/deactivate` | Desactivar usuario |
| POST | `/api/admin/invite` | Invitar usuario |
| GET | `/api/admin/companies` | Listar empresas |
| GET | `/api/admin/statistics` | Estadísticas |
| GET | `/api/admin/audit-log` | Log de auditoría |

---

### GET /api/admin/statistics

Obtiene estadísticas del sistema.

**Headers:**

```
Authorization: Bearer <access_token>
```

**Response (200 OK):**

```json
{
  "success": true,
  "data": {
    "overview": {
      "total_companies": 150,
      "total_users": 450,
      "total_analyses": 320,
      "total_arco_requests": 89,
      "total_rat_registries": 120
    },
    "compliance": {
      "avg_compliance_score": 0.65,
      "companies_compliant": 45,
      "companies_non_compliant": 105
    },
    "deadlines": {
      "pending_arco": 12,
      "upcoming_dpd_deadline": 25,
      "overdue": 3
    },
    "period": {
      "start": "2025-01-01T00:00:00Z",
      "end": "2025-01-15T23:59:59Z"
    }
  }
}
```

---

### GET /api/admin/audit-log

Obtiene el log de auditoría.

**Headers:**

```
Authorization: Bearer <access_token>
```

**Query Parameters:**

| Parámetro | Tipo | Descripción |
|-----------|------|-------------|
| page | int | Página |
| limit | int | Items por página |
| user_id | string | Filtrar por usuario |
| action | string | Filtrar por acción |
| start_date | string | Fecha inicio |
| end_date | string | Fecha fin |

**Response (200 OK):**

```json
{
  "success": true,
  "data": {
    "logs": [
      {
        "id": "log_123456",
        "user_id": "usr_123456",
        "user_email": "admin@empresa.com",
        "action": "LOGIN",
        "resource": "auth",
        "details": {
          "ip": "192.168.1.100",
          "user_agent": "Mozilla/5.0..."
        },
        "timestamp": "2025-01-15T10:30:00Z"
      },
      {
        "id": "log_123457",
        "user_id": "usr_123456",
        "user_email": "admin@empresa.com",
        "action": "CREATE_ANALYSIS",
        "resource": "gap_analysis",
        "details": {
          "analysis_id": "gap_123456"
        },
        "timestamp": "2025-01-15T10:35:00Z"
      }
    ],
    "pagination": {
      "page": 1,
      "limit": 50,
      "total": 1250
    }
  }
}
```

---

## Salud del Sistema

### Endpoints de Salud

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| GET | `/health` | Health check básico |
| GET | `/health/detailed` | Health check detallado |
| GET | `/` | Información de API |

---

### GET /health

Health check básico.

**Response (200 OK):**

```json
{
  "status": "healthy",
  "version": "1.0.0",
  "service": "ecuador-data-guard-api"
}
```

---

### GET /health/detailed

Health check detallado con estado de dependencias.

**Response (200 OK):**

```json
{
  "status": "healthy",
  "timestamp": "2025-01-15T10:30:00Z",
  "version": "1.0.0",
  "service": "ecuador-data-guard-api",
  "dependencies": {
    "database": "healthy",
    "chroma_db": "healthy",
    "ollama": "healthy"
  },
  "metrics": {
    "uptime_seconds": 86400,
    "memory_usage_mb": 256,
    "cpu_usage_percent": 15.5
  }
}
```

---

## Códigos de Error Comunes

| Código | Descripción |
|--------|-------------|
| 400 | Bad Request - Error en la solicitud |
| 401 | Unauthorized - Token inválido o expirado |
| 403 | Forbidden - Sin permisos suficientes |
| 404 | Not Found - Recurso no encontrado |
| 422 | Unprocessable Entity - Error de validación |
| 429 | Too Many Requests - Rate limit excedido |
| 500 | Internal Server Error - Error del servidor |

---

## Formatos de Fecha

- **Fecha y hora:** ISO 8601 (`2025-01-15T10:30:00Z`)
- **Fecha:** YYYY-MM-DD (`2025-01-15`)
- **Timezone:** UTC por defecto

---

## Rate Limits

| Rol | Peticiones/minuto |
|-----|-------------------|
| ADMIN | 1000 |
| DPD | 500 |
| EMPRESA_ADMIN | 200 |
| EMPRESA_USER | 100 |
| CONSULTOR | 150 |

---

**Documentación generada automáticamente para Ecuador Data Guard API v1.0.0**

*Para más detalles, consultar la documentación interactiva en `/docs`*
