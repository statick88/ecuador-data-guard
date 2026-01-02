# ============================================================================
# Ecuador Data Guard - Infrastructure Tests
# ============================================================================

import pytest
import os
from sqlalchemy import text
from sqlalchemy.engine import Engine
from database import engine, SessionLocal, Base


class TestDatabaseConnection:
    """Tests de conexión a base de datos"""
    
    def test_database_connection(self):
        """Debe poder conectarse a la base de datos"""
        # Intentar conectar
        with engine.connect() as conn:
            # Ejecutar una consulta simple
            result = conn.execute(text("SELECT 1"))
            assert result.scalar() == 1
    
    def test_session_creation(self):
        """Debe poder crear una sesión"""
        session = SessionLocal()
        assert session is not None
        session.close()
    
    def test_tables_can_be_created(self):
        """Debe poder crear todas las tablas"""
        # Crear tablas
        Base.metadata.create_all(bind=engine)
        
        # Verificar que existan las tablas
        with engine.connect() as conn:
            tables = conn.execute(text("""
                SELECT table_name 
                FROM information_schema.tables 
                WHERE table_schema = 'public'
                ORDER BY table_name;
            """)).fetchall()
            
            table_names = [t[0] for t in tables]
            
            # Verificar tablas principales
            expected_tables = [
                'companies',
                'users',
                'dpd_certificates',
                'gap_analyses',
                'arco_requests',
                'rat_registries',
                'notifications',
                'reminder_rules',
                'company_rate_limits',
                'usage_logs',
            ]
            
            for table in expected_tables:
                assert table in table_names, f"Tabla {table} no encontrada"
        
        # Limpiar
        Base.metadata.drop_all(bind=engine)
    
    def test_tables_can_be_dropped(self):
        """Debe poder eliminar todas las tablas"""
        # Crear tablas
        Base.metadata.create_all(bind=engine)
        
        # Eliminar tablas
        Base.metadata.drop_all(bind=engine)
        
        # Verificar que no queden tablas
        with engine.connect() as conn:
            tables = conn.execute(text("""
                SELECT COUNT(*) 
                FROM information_schema.tables 
                WHERE table_schema = 'public';
            """)).scalar()
            
            assert tables == 0


class TestEnvironmentVariables:
    """Tests de variables de entorno"""
    
    def test_database_url_is_set(self):
        """Debe tener DATABASE_URL configurado"""
        database_url = os.getenv("DATABASE_URL")
        assert database_url is not None, "DATABASE_URL no está configurada"
        assert "postgresql" in database_url, "DATABASE_URL no parece ser una URL de PostgreSQL"
    
    def test_ollama_host_is_set(self):
        """Debe tener OLLAMA_HOST configurado"""
        ollama_host = os.getenv("OLLAMA_HOST")
        assert ollama_host is not None, "OLLAMA_HOST no está configurado"
    
    def test_secret_key_is_set(self):
        """Debe tener SECRET_KEY configurado"""
        secret_key = os.getenv("SECRET_KEY")
        assert secret_key is not None, "SECRET_KEY no está configurado"
        assert secret_key != "changeme-in-production", "SECRET_KEY tiene el valor por defecto"


class TestModels:
    """Tests básicos de modelos SQLAlchemy"""
    
    def test_company_model_exists(self):
        """El modelo Company debe existir"""
        from database.models import Company
        assert Company is not None
        assert hasattr(Company, '__tablename__')
        assert Company.__tablename__ == 'companies'
    
    def test_user_model_exists(self):
        """El modelo User debe existir"""
        from database.models import User
        assert User is not None
        assert hasattr(User, '__tablename__')
        assert User.__tablename__ == 'users'
    
    def test_all_models_exist(self):
        """Todos los modelos deben existir"""
        from database.models import (
            Company, User, DPDCertificate, GapAnalysis,
            ARCORequest, RATRegistry, Notification,
            ReminderRule, CompanyRateLimit, UsageLog
        )
        
        models = [
            Company, User, DPDCertificate, GapAnalysis,
            ARCORequest, RATRegistry, Notification,
            ReminderRule, CompanyRateLimit, UsageLog
        ]
        
        for model in models:
            assert model is not None, f"Modelo {model.__name__} no existe"
            assert hasattr(model, '__tablename__')


class TestSchemas:
    """Tests básicos de schemas Pydantic"""
    
    def test_login_request_schema_exists(self):
        """El schema LoginRequest debe existir y validarse correctamente"""
        from database.schemas import LoginRequest
        
        # Schema válido
        data = {
            "email": "test@ecuadordataguard.ec",
            "password": "TestPassword123!"
        }
        login_request = LoginRequest(**data)
        
        assert login_request.email == data["email"]
        assert login_request.password == data["password"]
    
    def test_login_request_invalid_email(self):
        """Debe rechazar email inválido"""
        from database.schemas import LoginRequest
        from pydantic import ValidationError
        
        with pytest.raises(ValidationError):
            LoginRequest(
                email="email_invalido",
                password="TestPassword123!"
            )
    
    def test_login_request_short_password(self):
        """Debe rechazar contraseña muy corta"""
        from database.schemas import LoginRequest
        from pydantic import ValidationError
        
        with pytest.raises(ValidationError):
            LoginRequest(
                email="test@ecuadordataguard.ec",
                password="corta"
            )
    
    def test_all_schemas_exist(self):
        """Todos los schemas deben existir"""
        from database.schemas import (
            # Auth
            LoginRequest, LoginResponse, RegisterRequest, TokenResponse,
            # Company
            CompanyCreate, CompanyUpdate, CompanyResponse,
            # User
            UserCreate, UserUpdate, UserResponse,
            # Gap Analysis
            GapAnalysisCreate, GapAnalysisResponse,
            # ARCO
            ARCORequestCreate, ARCORequestUpdate, ARCORequestResponse,
            # RAT
            RATCreate, RATUpdate, RATResponse,
            # Notification
            NotificationCreate, NotificationUpdate, NotificationResponse,
            # DPD Certificate
            DPDCertificateCreate, DPDCertificateResponse,
        )
        
        schemas = [
            LoginRequest, LoginResponse, RegisterRequest, TokenResponse,
            CompanyCreate, CompanyUpdate, CompanyResponse,
            UserCreate, UserUpdate, UserResponse,
            GapAnalysisCreate, GapAnalysisResponse,
            ARCORequestCreate, ARCORequestUpdate, ARCORequestResponse,
            RATCreate, RATUpdate, RATResponse,
            NotificationCreate, NotificationUpdate, NotificationResponse,
            DPDCertificateCreate, DPDCertificateResponse,
        ]
        
        for schema in schemas:
            assert schema is not None, f"Schema {schema.__name__} no existe"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
