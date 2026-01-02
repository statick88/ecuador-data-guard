# Alembic Migrations

## Comandos básicos

### Crear una nueva migración

```bash
# Autogenerar migración basada en los modelos
alembic revision --autogenerate -m "descripcion de la migracion"

# Crear migración manual (vacía)
alembic revision -m "descripcion de la migracion"
```

### Aplicar migraciones

```bash
# Aplicar todas las migraciones pendientes
alembic upgrade head

# Aplicar hasta una revisión específica
alembic upgrade <revision_id>

# Aplicar una versión específica
alembic upgrade +1
```

### Deshacer migraciones

```bash
# Deshacer la última migración
alembic downgrade -1

# Deshacer hasta una revisión específica
alembic downgrade <revision_id>

# Deshacer todas las migraciones
alembic downgrade base
```

### Ver estado de las migraciones

```bash
# Ver la revisión actual
alembic current

# Ver el historial de migraciones
alembic history

# Ver las migraciones pendientes
alembic heads
```

## Notas importantes

- Los modelos están definidos en `backend/database/models/__init__.py`
- La URL de la base de datos se obtiene de la variable de entorno `DATABASE_URL`
- La migración inicial se generará con todos los modelos definidos
- Siempre revisa las migraciones autogeneradas antes de aplicarlas
