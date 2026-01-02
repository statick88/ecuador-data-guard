# Guía de Instalación

## Ecuador Data Guard

**Versión:** 1.0.0  
**Última actualización:** Enero 2025

---

## Tabla de Contenidos

1. [Requisitos del Sistema](#requisitos-del-sistema)
2. [Instalación con Docker Compose (Recomendado)](#instalación-con-docker-compose)
3. [Instalación Manual](#instalación-manual)
4. [Configuración Post-Instalación](#configuración-post-instalación)
5. [Verificación de la Instalación](#verificación-de-la-instalación)
6. [Solución de Problemas](#solución-de-problemas)

---

## 1. Requisitos del Sistema

### 1.1 Requisitos Mínimos

| Componente | Mínimo | Recomendado |
|------------|--------|-------------|
| CPU | 4 cores | 8+ cores |
| RAM | 8 GB | 16+ GB |
| Almacenamiento | 50 GB SSD | 100+ GB SSD |
| Red | 100 Mbps | 1 Gbps |

### 1.2 Software Requerido

| Software | Versión Mínima | Propósito |
|----------|----------------|-----------|
| Docker | 24.0+ | Contenedores |
| Docker Compose | 2.20+ | Orquestación |
| Git | 2.0+ | Control de versiones |
| Navegador web | Moderno | Acceso a la UI |

### 1.3 Puertos Requeridos

| Puerto | Servicio | Descripción |
|--------|----------|-------------|
| 5432 | PostgreSQL | Base de datos |
| 6379 | Redis | Rate limiting (opcional) |
| 8000 | Backend API | API REST |
| 3000 | Frontend | Aplicación web |
| 11434 | Ollama | Modelos LLM |

---

## 2. Instalación con Docker Compose (Recomendado)

### 2.1 Clonar el Repositorio

```bash
# Clonar el repositorio
git clone https://github.com/tu-organizacion/ecuador-data-guard.git
cd ecuador-data-guard
```

### 2.2 Configurar Variables de Entorno

```bash
# Copiar el archivo de ejemplo
cp .env.example .env

# Editar el archivo de configuración
nano .env
```

**Archivo `.env` recomendado:**

```bash
# Base de datos
POSTGRES_USER=admin
POSTGRES_PASSWORD=changeme-in-production
POSTGRES_DB=ecuador_data_guard
POSTGRES_PORT=5432

# Backend
BACKEND_PORT=8000
SECRET_KEY=your-super-secret-key-here-use-openssl-rand-hex-32
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7

# Ollama
OLLAMA_MODELS=llama3.3,mistral

# Email (SMTP)
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-app-password
EMAIL_FROM=noreply@tu-dominio.ec
EMAIL_FROM_NAME=Ecuador Data Guard

# Frontend
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_ENVIRONMENT=development

# Redis (opcional)
REDIS_PASSWORD=changeme-in-production

# Environment
ENVIRONMENT=development
DEBUG=true
```

### 2.3 Iniciar los Servicios

```bash
# Iniciar todos los servicios
docker-compose up -d

# Verificar que los servicios estén corriendo
docker-compose ps
```

### 2.4 Verificar Servicios

```bash
# Verificar logs del backend
docker-compose logs backend

# Verificar logs del frontend
docker-compose logs frontend

# Verificar logs de la base de datos
docker-compose logs postgres
```

### 2.5 Esperar a que los Servicios Estén Listos

```bash
# Esperar a que la base de datos esté lista
docker-compose exec postgres pg_isready -U admin

# Esperar a que Ollama esté listo
curl http://localhost:11434/api/tags

# Verificar que el backend responde
curl http://localhost:8000/health
```

---

## 3. Instalación Manual

### 3.1 Instalación del Backend

#### 3.1.1 Requisitos Previos

```bash
# Instalar Python 3.11+
python3 --version

# Instalar PostgreSQL 16
sudo apt-get update
sudo apt-get install -y postgresql-16 postgresql-contrib

# Instalar dependencias del sistema
sudo apt-get install -y libpq-dev pkg-config
```

#### 3.1.2 Crear Entorno Virtual

```bash
# Crear directorio del proyecto
mkdir -p ~/ecuador-data-guard
cd ~/ecuador-data-guard

# Crear entorno virtual
python3 -m venv venv
source venv/bin/activate  # En Windows: venv\Scripts\activate

# Actualizar pip
pip install --upgrade pip
```

#### 3.1.3 Instalar Dependencias

```bash
# Navegar al directorio backend
cd backend

# Instalar dependencias
pip install -r requirements.txt
```

#### 3.1.4 Configurar Base de Datos

```bash
# Crear base de datos
sudo -u postgres psql
```

```sql
CREATE DATABASE ecuador_data_guard;
CREATE USER admin WITH ENCRYPTED PASSWORD 'changeme-in-production';
GRANT ALL PRIVILEGES ON DATABASE ecuador_data_guard TO admin;
ALTER DATABASE ecuador_data_guard OWNER TO admin;
\q
```

#### 3.1.5 Configurar Variables de Entorno

```bash
# Crear archivo .env
cat > .env << EOF
DATABASE_URL=postgresql+psycopg2://admin:changeme-in-production@localhost:5432/ecuador_data_guard
SECRET_KEY=your-super-secret-key-here
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7
OLLAMA_HOST=http://localhost:11434
ENVIRONMENT=development
DEBUG=true
EOF
```

#### 3.1.6 Ejecutar Migraciones

```bash
# Ejecutar migraciones
alembic upgrade head
```

#### 3.1.7 Iniciar el Backend

```bash
# Iniciar servidor de desarrollo
uvicorn api.main:app --host 0.0.0.0 --port 8000 --reload
```

### 3.2 Instalación del Frontend

#### 3.2.1 Requisitos Previos

```bash
# Instalar Node.js 20+
curl -fsSL https://deb.nodesource.com/setup_20.x | sudo -E bash -
sudo apt-get install -y nodejs
node --version
npm --version
```

#### 3.2.2 Instalar Dependencias

```bash
# Navegar al directorio frontend
cd frontend

# Instalar dependencias
npm install
```

#### 3.2.3 Configurar Variables de Entorno

```bash
# Crear archivo .env.local
cat > .env.local << EOF
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_ENVIRONMENT=development
EOF
```

#### 3.2.4 Iniciar el Frontend

```bash
# Iniciar servidor de desarrollo
npm run dev
```

### 3.3 Instalación de Ollama

```bash
# Instalar Ollama
curl -fsSL https://ollama.ai/install.sh | sh

# Iniciar servicio
sudo systemctl start ollama
sudo systemctl enable ollama

# Descargar modelos
ollama pull llama3.3
ollama pull mistral
```

---

## 4. Configuración Post-Instalación

### 4.1 Crear Usuario Administrador

```bash
# Acceder al contenedor del backend
docker-compose exec backend bash

# Crear superusuario (o usar el endpoint de registro)
python -c "
from auth.auth_handler import AuthHandler
from database.models import User, Company, UserRole
from database import SessionLocal

db = SessionLocal()
handler = AuthHandler()

# Crear empresa
company = Company(
    nombre='Admin Company',
    ruc='9999999999001',
    sector='Tecnología',
    volumen_negocio_anual=1000000
)
db.add(company)
db.commit()

# Crear usuario admin
user = User(
    email='admin@ecuatordataguard.ec',
    hashed_password=handler.hash_password('Admin123!@#'),
    role=UserRole.ADMIN,
    company_id=company.id
)
db.add(user)
db.commit()
print('Usuario admin creado')
"
```

### 4.2 Descargar Modelos de IA

```bash
# Descargar modelo Llama 3.3 (requiere ~70GB RAM para carga completa)
docker-compose exec ollama ollama pull llama3.3

# Descargar modelo Mistral (requiere ~7GB RAM)
docker-compose exec ollama ollama pull mistral
```

### 4.3 Configurar SSL (Producción)

```bash
# Instalar Certbot
sudo apt-get install -y certbot python3-certbot-nginx

# Obtener certificado
sudo certbot --nginx -d tu-dominio.ec -d www.tu-dominio.ec
```

### 4.4 Configurar Backups

```bash
# Crear script de backup
cat > /opt/backup-db.sh << 'EOF'
#!/bin/bash
DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_DIR=/opt/backups
docker-compose exec -T postgres pg_dump -U admin ecuador_data_guard | gzip > $BACKUP_DIR/db_$DATE.sql.gz
# Mantener solo los últimos 30 días
find $BACKUP_DIR -name "*.sql.gz" -mtime +30 -delete
EOF

chmod +x /opt/backup-db.sh

# Agregar al cron
echo "0 2 * * * /opt/backup-db.sh" | sudo tee -a /var/spool/cron/crontabs/root
```

---

## 5. Verificación de la Instalación

### 5.1 Verificar Servicios

```bash
# Verificar estado de servicios
docker-compose ps

# Verificar endpoints de salud
curl http://localhost:8000/health
# Output: {"status":"healthy","version":"1.0.0","service":"ecuador-data-guard-api"}

curl http://localhost:8000/health/detailed
# Output: {"status":"healthy","dependencies":{"database":"healthy",...}}
```

### 5.2 Verificar Frontend

```bash
# Acceder a http://localhost:3000
# Verificar que la página carga correctamente
```

### 5.3 Verificar API Documentation

```bash
# Acceder a la documentación Swagger
# http://localhost:8000/docs
```

### 5.4 Verificar Modelos de IA

```bash
# Verificar que Ollama responde
curl http://localhost:11434/api/tags
# Output: {"models":[{"name":"llama3.3"...}]}
```

### 5.5 Ejecutar Tests

```bash
# Backend tests
cd backend
pytest tests/ -v --tb=short

# Frontend tests
cd frontend
npm test
```

---

## 6. Solución de Problemas

### 6.1 Problemas con Docker

**Problema: Los contenedores no inician**

```bash
# Verificar logs de errores
docker-compose logs

# Verificar conflictos de puertos
netstat -tulpn | grep :5432
netstat -tulpn | grep :8000

# Reiniciar servicios
docker-compose down
docker-compose up -d
```

**Problema: Error de memoria con Ollama**

```bash
# Verificar uso de memoria
docker stats

# Reducir memoria asignada a Ollama
docker-compose exec ollama ollama serve --memory 4g
```

### 6.2 Problemas con la Base de Datos

**Problema: No se puede conectar a PostgreSQL**

```bash
# Verificar estado de PostgreSQL
docker-compose exec postgres pg_isready -U admin

# Verificar credenciales en .env
cat .env | grep DATABASE_URL

# Reiniciar PostgreSQL
docker-compose restart postgres
```

**Problema: Error de migración**

```bash
# Verificar estado de migraciones
docker-compose exec backend alembic current

# Recrear base de datos
docker-compose exec backend alembic downgrade base
docker-compose exec backend alembic upgrade head
```

### 6.3 Problemas con el Backend

**Problema: Error de importación**

```bash
# Verificar instalación de dependencias
docker-compose exec backend pip list

# Reinstalar dependencias
docker-compose exec backend pip install -r requirements.txt
```

**Problema: Error de CORS**

```bash
# Verificar configuración de CORS
grep -r "CORS" backend/config/settings.py

# Actualizar orígenes permitidos
# Editar .env: CORS_ORIGINS=http://localhost:3000,https://tu-dominio.ec
```

### 6.4 Problemas con el Frontend

**Problema: Error de compilación**

```bash
# Verificar instalación de dependencias
cd frontend
npm install

# Limpiar caché
npm run clean
npm run build
```

**Problema: No conecta con el backend**

```bash
# Verificar URL del API
cat frontend/.env.local | grep NEXT_PUBLIC_API_URL

# Probar conectividad
curl http://localhost:8000/health
```

### 6.5 Problemas con Ollama

**Problema: Modelo no disponible**

```bash
# Verificar modelos instalados
curl http://localhost:11434/api/tags

# Descargar modelo
docker-compose exec ollama ollama pull llama3.3

# Verificar logs
docker-compose logs ollama
```

### 6.6 Logs y Monitoreo

```bash
# Ver logs en tiempo real
docker-compose logs -f

# Ver logs de un servicio específico
docker-compose logs -f backend
docker-compose logs -f frontend
docker-compose logs -f postgres

# Ver uso de recursos
docker stats
```

---

## 7. Actualización

### 7.1 Actualizar desde Docker

```bash
# Hacer backup antes de actualizar
/opt/backup-db.sh

# Obtener última versión
git pull origin main

# Reconstruir y reiniciar
docker-compose down
docker-compose build --no-cache
docker-compose up -d

# Ejecutar migraciones si existen
docker-compose exec backend alembic upgrade head
```

### 7.2 Actualizar Modelos de IA

```bash
# Actualizar modelo
docker-compose exec ollama ollama pull llama3.3

# Reiniciar servicio
docker-compose restart ollama
```

---

## 8. Desinstalación

### 8.1 Eliminar Contenedores y Volúmenes

```bash
# Detener servicios
docker-compose down -v

# Eliminar imágenes
docker rmi ecuador-data-guard-backend
docker rmi ecuador-data-guard-frontend

# Eliminar volúmenes de datos
docker volume rm ecuador-data-guard_postgres_data
docker volume rm ecuador-data-guard_ollama_data
docker volume rm ecuador-data-guard_redis_data
```

### 8.2 Eliminar Base de Datos

```bash
# Eliminar base de datos PostgreSQL
sudo -u postgres psql
DROP DATABASE ecuador_data_guard;
DROP USER admin;
\q
```

---

## 9. Configuración de Producción

### 9.1 Variables de Entorno de Producción

```bash
# .env.production
ENVIRONMENT=production
DEBUG=false

# Seguridad
SECRET_KEY=<usar-openssl-rand-hex-32-para-generar>
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7

# Base de datos
DATABASE_URL=postgresql+psycopg2://<user>:<password>@<host>:5432/<db>

# Email (usar SMTP real)
SMTP_HOST=smtp.tu-dominio.ec
SMTP_PORT=587
SMTP_USER=notificaciones@tu-dominio.ec
SMTP_PASSWORD=<password-seguro>

# Dominios
CORS_ORIGINS=https://tu-dominio.ec,https://www.tu-dominio.ec
NEXT_PUBLIC_API_URL=https://api.tu-dominio.ec
```

### 9.2 Docker Compose de Producción

```bash
# Usar configuración de producción
docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d
```

---

**Guía de instalación completada.**

*Para soporte técnico, contactar: support@ecuatordataguard.ec*
