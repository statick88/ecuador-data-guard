# Manual de Usuario

## Ecuador Data Guard

**Versión:** 1.0.0  
**Última actualización:** Enero 2025

---

## Tabla de Contenidos

1. [Introducción](#introducción)
2. [Primeros Pasos](#primeros-pasos)
3. [Dashboard](#dashboard)
4. [Diagnóstico de Cumplimiento](#diagnóstico-de-cumplimiento)
5. [Gestión ARCO-PAL](#gestión-arco-pal)
6. [Registros RAT](#registros-rat)
7. [Notificaciones](#notificaciones)
8. [Configuración](#configuración)

---

## 1. Introducción

### 1.1 ¿Qué es Ecuador Data Guard?

Ecuador Data Guard es una plataforma de inteligencia artificial diseñada para ayudarte a cumplir con la Ley Orgánica de Protección de Datos Personales (LOPDP) de Ecuador. El sistema te permite:

- **Diagnosticar** tu nivel de cumplimiento con la LOPDP
- **Gestionar** solicitudes de derechos ARCO-PAL
- **Crear** Registros de Actividades de Tratamiento (RAT)
- **Recibir alertas** sobre plazos críticos
- **Calcular** multas potenciales por incumplimiento

### 1.2 Roles de Usuario

| Rol | Descripción |
|-----|-------------|
| **ADMIN** | Acceso total al sistema |
| **DPD** | Delegado de Protección de Datos (auditoría y certificación) |
| **EMPRESA_ADMIN** | Administrador de empresa (gestiona usuarios) |
| **EMPRESA_USER** | Usuario estándar de empresa |
| **CONSULTOR** | Consultor externo (acceso limitado) |

### 1.3 Plazos Críticos LOPDP

| Plazo | Obligación | Fecha Límite |
|-------|------------|--------------|
| **15 días** | Responder solicitudes ARCO-PAL | Según solicitud |
| **72 horas** | Notificar brechas a SPDP | Desde detección |
| **31/12/2025** | Registrar DPD ante SPDP | 31 de diciembre de 2025 |
| **Anual** | Actualizar RAT | Cada año |

---

## 2. Primeros Pasos

### 2.1 Registro

1. Accede a la aplicación: `https://tu-dominio.ec`
2. Haz clic en **"Registrarse"**
3. Completa el formulario con:
   - Tu correo electrónico
   - Contraseña segura
   - Nombre de la empresa
   - Tipo de empresa (PYME, Grande, etc.)
   - Número de empleados
   - Volumen anual de negocio

4. Haz clic en **"Crear Cuenta"**

### 2.2 Inicio de Sesión

1. Accede a: `https://tu-dominio.ec/auth/login`
2. Ingresa tu email y contraseña
3. Haz clic en **"Iniciar Sesión"**

### 2.3 Configuración Inicial

После iniciar sesión por primera vez:

1. **Verifica tu email** (si está configurado)
2. **Completa el perfil de la empresa** en Configuración
3. **Sube el certificado DPD** si ya tienes uno
4. **Revisa las notificaciones** de bienvenida

---

## 3. Dashboard

### 3.1 Resumen del Dashboard

El dashboard te muestra una vista general del cumplimiento de tu empresa:

```
┌─────────────────────────────────────────────────────────────┐
│  Ecuador Data Guard          🔔 2  ⚙️  👤 Admin            │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  📊 Cumplimiento LOPDP                                      │
│  ┌─────────────────────────────────────┐                    │
│  │           ████████████ 72%           │  Nivel: BUENO     │
│  └─────────────────────────────────────┘                    │
│                                                             │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────┐  │
│  │ 📋 5 Obligaciones│  │ ⚠️ 3 Pendientes │  │ ⏰ 15 días  │  │
│  │    Cumplidas    │  │   por revisar   │  │   restante  │  │
│  └─────────────────┘  └─────────────────┘  └─────────────┘  │
│                                                             │
│  📈 Próximas Tareas                                         │
│  • Completar RAT (2 actividades)                            │
│  • Responder solicitud ARCO de Carlos López                 │
│  • Actualizar política de privacidad                        │
│                                                             │
│  🔔 Notificaciones                                          │
│  • Recordatorio: DPD vence en 30 días                       │
│  • Diagnóstico completado                                   │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

### 3.2 Métricas Principales

| Métrica | Descripción | Valor Esperado |
|---------|-------------|----------------|
| **Score de Cumplimiento** | Porcentaje total de cumplimiento | > 70% |
| **Nivel de Riesgo** | Clasificación SPDP | MEDIO o inferior |
| **Obligaciones Cumplidas** | Count de obligaciones OK | 10+ de 15 |
| **Días para Siguiente Plazo** | Countdown | > 30 días |

---

## 4. Diagnóstico de Cumplimiento

### 4.1 Realizar un Nuevo Diagnóstico

1. Navega a **"Diagnóstico"** en el menú lateral
2. Haz clic en **"Nuevo Diagnóstico"**
3. Completa la información de la empresa:
   - Tipo de empresa
   - Número de empleados
   - Volumen de datos procesados

4. Responde el checklist de obligaciones:
   - ✅ Cumplida
   - ⚠️ Parcialmente cumplida
   - ❌ No cumplida

5. Sube evidencias (documentos, políticas)
6. Haz clic en **"Analizar"**

### 4.2 Interpretar Resultados

```
┌─────────────────────────────────────────────────────────────┐
│  Resultados del Diagnóstico                                 │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  Score: 72%  ████████████████░░░  Nivel: BUENO              │
│                                                             │
│  Resumen:                                                   │
│  • Cumplidas: 8 obligaciones                                │
│  • Parciales: 4 obligaciones                                │
│  • Incumplidas: 3 obligaciones                              │
│                                                             │
│  ⚠️ Hallazgos Críticos:                                     │
│  1. DPD no registrado (Plazo: 31/12/2025)                   │
│  2. RAT incompleto                                          │
│  3. Sin sistema de notificación de brechas                  │
│                                                             │
│  💰 Riesgo de Multa:                                        │
│  Estimada: $15,000 - $50,000                                │
│                                                             │
│  🎯 Acciones Prioritarias:                                  │
│  1. Registrar DPD antes del 31/12/2025                      │
│  2. Completar el RAT                                        │
│  3. Implementar sistema de brechas                          │
│                                                             │
│  [📄 Descargar PDF]  [📊 Ver Matriz de Riesgos]             │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

### 4.3 Matriz de Riesgos

La matriz de riesgos SPDP muestra:

| Factor | Score | Nivel | Mitigación |
|--------|-------|-------|------------|
| Volumetría | 30 | BAJO | Clasificar datos |
| Sensibilidad | 60 | MEDIO | Reforzar seguridad |
| Transparencia | 45 | MEDIO | Actualizar política |
| **Total** | **45** | **MEDIO** | - |

### 4.4 Calcular Multas

En la sección de multas puedes:

1. Ver la multa estimada según tu volumen de negocio
2. Conocer los factores de cálculo
3. Obtener recomendaciones para reducir el riesgo

---

## 5. Gestión ARCO-PAL

### 5.1 ¿Qué es ARCO-PAL?

**ARCO-PAL** son los derechos de los titulares de datos personales:

| Derecho | Descripción | Tu Responsabilidad |
|---------|-------------|-------------------|
| **A**ccess (Acceso) | El titular puede obtener sus datos | Proporcionar copia en 15 días |
| **R**ectification (Rectificación) | Corregir datos inexactos | Actualizar en 15 días |
| **C**ancellation (Cancelación) | Eliminar datos | Eliminar en 15 días |
| **O**position (Oposición) | Oponerce al tratamiento | Respetar en 15 días |
| **P**ortability (Portabilidad) | Obtener datos estructurados | Proporcionar en 15 días |
| **A**ccess (Acceso) | - | - |
| **L**imitation (Limitación) | Restringir tratamiento | Aplicar en 15 días |

### 5.2 Ver Solicitudes Pendientes

1. Navega a **"ARCO-PAL"** en el menú
2. Verás una lista de solicitudes con su estado:

| Estado | Color | Significado |
|--------|-------|-------------|
| Pendiente | 🟡 Amarillo | Sin revisar |
| En Proceso | 🔵 Azul | En gestión |
| Respondida | 🟢 Verde | Completada |
| Vencida | 🔴 Rojo | Pasó el plazo de 15 días |

### 5.3 Responder una Solicitud

1. Haz clic en la solicitud
2. Revisa la información del titular
3. Genera una respuesta automática con IA o redacta manualmente
4. Aprueba o edita la respuesta
5. Haz clic en **"Enviar Respuesta"**

### 5.4 Verificar Plazo de 15 Días

El sistema te alerta cuando:

- Quedan menos de 7 días para responder
- Quedan menos de 3 días para responder
- La solicitud está vencida

---

## 6. Registros RAT

### 6.1 ¿Qué es el RAT?

El **Registro de Actividades de Tratamiento (RAT)** es un documento obligatorio que debe contener:

- Nombre de la actividad
- Finalidad del tratamiento
- Categorías de datos
- Base legal
- Destinatarios de los datos
- Transferencias internacionales
- Medidas de seguridad

### 6.2 Crear un Nuevo RAT

1. Navega a **"RAT"** en el menú
2. Haz clic en **"Nuevo Registro"**
3. Agrega actividades de tratamiento:

```
Formulario de Actividad:
─────────────────────────────────────────
Nombre: Gestión de Clientes
Finalidad: Mantener relación comercial
Categorías de datos:
  ✅ Nombres y apellidos
  ✅ Email
  ✅ Teléfono
  ✅ Dirección
  ⬜ Datos financieros (sensibles)

Base Legal:
  ✅ Contrato
  ⬜ Consentimiento
  ⬜ Obligación legal

Destinatarios:
  ✅ Departamento de ventas
  ⬜ Contabilidad
  ⬜ Terceros

¿Datos sensibles? ☑️ Sí
¿Transferencias internacionales? ☐ No
─────────────────────────────────────────
```

4. Guarda la actividad
5. Agrega más actividades según sea necesario
6. Valida el registro completo

### 6.3 Validar Completitud

El sistema verifica que el RAT tenga:

- ✅ Nombre y propósito claros
- ✅ Base legal definida
- ✅ Categorías de datos completas
- ✅ Medidas de seguridad documentadas
- ✅ Destinatarios identificados

### 6.4 Descargar RAT en PDF

1. Abre el registro RAT
2. Haz clic en **"Descargar PDF"**
3. El PDF contiene todas las actividades y es válido para presentar a la SPDP

---

## 7. Notificaciones

### 7.1 Centro de Notificaciones

Accede desde el icono de 🔔 en el header. Tipos de notificaciones:

| Tipo | Icono | Descripción |
|------|-------|-------------|
| Recordatorio | ⏰ | Plazo próximo a vencer |
| Alerta | ⚠️ | Incumplimiento detectado |
| Información | ℹ️ | Información general |
| Éxito | ✅ | Operación completada |

### 7.2 Configurar Preferencias

1. Ve a **"Configuración"** → **"Notificaciones"**
2. Configura:
   - ✅ Notificaciones por email
   - ✅ Recordatorios de plazos
   - ✅ Resumen semanal
   - ✅ Alertas críticas

3. Configura días de anticipación:
   - 30 días antes
   - 15 días antes
   - 7 días antes
   - 3 días antes
   - 1 día antes

### 7.3 Reglas de Recordatorio

Crea reglas personalizadas para:

- Recordatorios de DPD
- Renovación de certificados
- Fechas límite de ARCO
- Actualizaciones de RAT

---

## 8. Configuración

### 8.1 Perfil de la Empresa

En **"Configuración"** → **"Empresa"**:

| Campo | Descripción |
|-------|-------------|
| Nombre | Razón social |
| RUC | Identificación tributaria |
| Sector | Actividad económica |
| Tamaño | PYME o Grande |
| DPD | Nombre del Delegado |

### 8.2 Gestión de Usuarios

Si eres **EMPRESA_ADMIN**, puedes:

| Acción | Descripción |
|--------|-------------|
| Invitar usuarios | Enviar invitación por email |
| Asignar roles | Admin, Usuario, Consultor |
| Desactivar acceso | Revocar acceso temporal |
| Ver actividad | Historial de acciones |

### 8.3 Subir Certificado DPD

1. Ve a **"Configuración"** → **"Certificado DPD"**
2. Sube el certificado en formato PDF, PNG o JPG
3. Ingresa el número de registro SPDP
4. Establece la fecha de expiración
5. Guarda

### 8.4 Cambiar Contraseña

1. Ve a **"Configuración"** → **"Seguridad"**
2. Ingresa tu contraseña actual
3. Ingresa la nueva contraseña
4. Confirma la nueva contraseña
5. Guarda los cambios

**Requisitos de contraseña:**
- Mínimo 8 caracteres
- Al menos una mayúscula
- Al menos un número
- Al menos un carácter especial

---

## 9. Preguntas Frecuentes

### ¿Cuánto cuesta usar Ecuador Data Guard?

Ecuador Data Guard ofrece un plan gratuito con funcionalidades básicas y planes premium con más usuarios y análisis.

### ¿Mis datos están seguros?

Sí. Ecuador Data Guard opera on-premise (en tus servidores) y cumple con los más altos estándares de seguridad. Los datos nunca salen de tu infraestructura.

### ¿Puedo usar el sistema sin conexión a internet?

Sí, el sistema completo funciona en tu red local. Solo necesitas internet para recibir actualizaciones.

### ¿Qué pasa si no cumplo con la LOPDP?

Las multas pueden alcanzar hasta el 1% de tu volumen de negocio anual. Ecuador Data Guard te ayuda a identificar y corregir incumplimientos.

### ¿Necesito un DPD?

Sí, la LOPDP requiere que las empresas designen un Delegado de Protección de Datos. El sistema te ayuda a gestionar esta obligación.

---

## 10. Soporte

### Contacto

- **Email:** support@ecuatordataguard.ec
- **Teléfono:** +593 2 123 4567
- **Horario:** Lunes a Viernes 9:00 - 18:00

### Recursos Adicionales

- [Documentación técnica](../arquitectura.md)
- [Referencia API](../api_documentation.md)
- [Guía de instalación](../instalacion.md)

---

**Manual de usuario completado.**

*Ecuador Data Guard - Protegiendo datos personales con inteligencia artificial*
