# ============================================================================
# Ecuador Data Guard - Pytest Configuration
# ============================================================================

import pytest
import os
from typing import Generator, AsyncGenerator
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from fastapi.testclient import TestClient
from database import Base, get_db
from api.main import app


# Database URL para testing
TEST_DATABASE_URL = os.getenv(
    "TEST_DATABASE_URL",
    "postgresql+psycopg2://admin:changeme@localhost:5432/ecuador_data_guard_test"
)

# Crear engine de testing
test_engine = create_engine(
    TEST_DATABASE_URL,
    pool_pre_ping=True,
    poolclass=None,  # NullPool para testing
)

# Crear SessionLocal de testing
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)


@pytest.fixture(scope="function")
def db_session() -> Generator[Session, None, None]:
    """
    Fixture para crear una sesión de base de datos de prueba.
    
    Crea todas las tablas al inicio y las elimina al final.
    """
    # Crear tablas
    Base.metadata.create_all(bind=test_engine)
    
    # Crear sesión
    session = TestingSessionLocal()
    
    try:
        yield session
    finally:
        session.close()
        # Eliminar tablas
        Base.metadata.drop_all(bind=test_engine)


@pytest.fixture(scope="function")
def client(db_session: Session) -> TestClient:
    """
    Fixture para crear un cliente de prueba de FastAPI.
    
    Sobrescribe la dependencia get_db para usar la sesión de prueba.
    """
    def override_get_db():
        try:
            yield db_session
        finally:
            pass
    
    app.dependency_overrides[get_db] = override_get_db
    
    with TestClient(app) as test_client:
        yield test_client
    
    app.dependency_overrides.clear()


@pytest.fixture(scope="function")
def test_user_data() -> dict:
    """Fixture para datos de usuario de prueba"""
    return {
        "email": "test@ecuadordataguard.ec",
        "password": "TestPassword123!",
        "password_confirm": "TestPassword123!",
        "nombre": "Usuario",
        "apellido": "Prueba",
        "role": "empresa_admin",
    }


@pytest.fixture(scope="function")
def test_company_data() -> dict:
    """Fixture para datos de compañía de prueba"""
    return {
        "nombre": "Empresa de Prueba",
        "ruc": "1234567890123",
        "sector": "Tecnología",
        "tamano": "mediana",
        "volumen_negocio_anual": 1000000.0,
        "num_empleados": 50,
        "email_contacto": "contacto@empresa.prueba",
        "telefono": "0234567890",
        "direccion": "Av. Principal 123",
        "ciudad": "Quito",
        "provincia": "Pichincha",
    }


@pytest.fixture(scope="session")
def event_loop_policy():
    """
    Fixture para configurar el event loop de testing con asyncio.
    """
    import asyncio
    return asyncio.WindowsSelectorEventLoopPolicy()


# Configuración de pytest
def pytest_configure(config):
    """Configuración adicional de pytest"""
    import sys
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
