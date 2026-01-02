# ============================================================================
# Ecuador Data Guard - Authentication Handler
# ============================================================================

import os
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
import jwt
from passlib.context import CryptContext
from fastapi import HTTPException, status, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from pydantic import ValidationError

from database import get_db
from database.models import User, UserRole
from database.schemas import TokenData

# Configuración desde variables de entorno
SECRET_KEY = os.getenv("SECRET_KEY", "changeme-in-production-use-openssl-rand-hex-32")
ALGORITHM = os.getenv("ALGORITHM", "HS256")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30"))
REFRESH_TOKEN_EXPIRE_DAYS = int(os.getenv("REFRESH_TOKEN_EXPIRE_DAYS", "7"))


class AuthHandler:
    """
    Manejador de autenticación JWT
    
    Responsibilities:
    - Encriptar y verificar contraseñas
    - Generar access tokens
    - Generar refresh tokens
    - Validar tokens JWT
    - Obtener usuario desde token
    
    Attributes:
        pwd_context: Contexto de encriptación bcrypt
        secret_key: Clave secreta para tokens
        algorithm: Algoritmo JWT
        access_expire_minutes: Minutos de expiración access token
        refresh_expire_days: Días de expiración refresh token
    """
    
    def __init__(self):
        self.pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
        self.secret_key = SECRET_KEY
        self.algorithm = ALGORITHM
        self.access_expire_minutes = ACCESS_TOKEN_EXPIRE_MINUTES
        self.refresh_expire_days = REFRESH_TOKEN_EXPIRE_DAYS
    
    # =========================================================================
    # PASSWORD MANAGEMENT
    # =========================================================================
    
    def hash_password(self, password: str) -> str:
        """
        Encripta una contraseña usando bcrypt
        
        Args:
            password: Contraseña en texto plano
            
        Returns:
            Contraseña encriptada
        """
        return self.pwd_context.hash(password)
    
    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        """
        Verifica una contraseña contra su hash
        
        Args:
            plain_password: Contraseña en texto plano
            hashed_password: Hash de la contraseña guardada
            
        Returns:
            True si la contraseña es correcta
        """
        return self.pwd_context.verify(plain_password, hashed_password)
    
    def validate_password_strength(self, password: str) -> tuple[bool, str]:
        """
        Valida la fortaleza de una contraseña
        
        Args:
            password: Contraseña a validar
            
        Returns:
            Tuple (is_valid, error_message)
        """
        if len(password) < 8:
            return False, "La contraseña debe tener al menos 8 caracteres"
        
        if not any(c.isupper() for c in password):
            return False, "La contraseña debe contener al menos una mayúscula"
        
        if not any(c.islower() for c in password):
            return False, "La contraseña debe contener al menos una minúscula"
        
        if not any(c.isdigit() for c in password):
            return False, "La contraseña debe contener al menos un número"
        
        special_chars = "!@#$%^&*()_+-=[]{}|;:,.<>?"
        if not any(c in special_chars for c in password):
            return False, f"La contraseña debe contener al menos un carácter especial ({special_chars})"
        
        return True, ""
    
    # =========================================================================
    # TOKEN GENERATION
    # =========================================================================
    
    def create_access_token(self, 
                           user_id: str, 
                           role: UserRole,
                           additional_claims: Optional[Dict[str, Any]] = None,
                           expires_delta: Optional[timedelta] = None) -> str:
        """
        Crea un access token JWT
        
        Args:
            user_id: ID del usuario
            role: Rol del usuario
            additional_claims: Claims adicionales opcionales
            expires_delta: Tiempo de expiración personalizado
            
        Returns:
            JWT access token encoded
        """
        if expires_delta:
            expire = datetime.utcnow() + expires_delta
        else:
            expire = datetime.utcnow() + timedelta(minutes=self.access_expire_minutes)
        
        claims = {
            "sub": str(user_id),
            "role": role.value,
            "exp": expire,
            "iat": datetime.utcnow(),
            "type": "access",
            "jti": self._generate_jti()  # JWT ID único
        }
        
        if additional_claims:
            claims.update(additional_claims)
        
        encoded_jwt = jwt.encode(claims, self.secret_key, algorithm=self.algorithm)
        return encoded_jwt
    
    def create_refresh_token(self, 
                            user_id: str, 
                            role: UserRole,
                            expires_delta: Optional[timedelta] = None) -> str:
        """
        Crea un refresh token JWT
        
        Args:
            user_id: ID del usuario
            role: Rol del usuario
            expires_delta: Tiempo de expiración personalizado
            
        Returns:
            JWT refresh token encoded
        """
        if expires_delta:
            expire = datetime.utcnow() + expires_delta
        else:
            expire = datetime.utcnow() + timedelta(days=self.refresh_expire_days)
        
        claims = {
            "sub": str(user_id),
            "role": role.value,
            "exp": expire,
            "iat": datetime.utcnow(),
            "type": "refresh",
            "jti": self._generate_jti()
        }
        
        encoded_jwt = jwt.encode(claims, self.secret_key, algorithm=self.algorithm)
        return encoded_jwt
    
    def create_tokens_pair(self, user_id: str, role: UserRole) -> Dict[str, str]:
        """
        Crea un par de tokens (access + refresh)
        
        Args:
            user_id: ID del usuario
            role: Rol del usuario
            
        Returns:
            Dict con access_token, refresh_token, token_type, expires_in
        """
        access_token = self.create_access_token(user_id, role)
        refresh_token = self.create_refresh_token(user_id, role)
        
        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer",
            "expires_in": self.access_expire_minutes * 60  # segundos
        }
    
    # =========================================================================
    # TOKEN VALIDATION
    # =========================================================================
    
    def decode_token(self, token: str, expected_type: str = "access") -> TokenData:
        """
        Decodifica y valida un token JWT
        
        Args:
            token: JWT token
            expected_type: Tipo esperado ('access' o 'refresh')
            
        Returns:
            TokenData con los claims del token
            
        Raises:
            HTTPException: Si el token es inválido o expirado
        """
        try:
            payload = jwt.decode(
                token, 
                self.secret_key, 
                algorithms=[self.algorithm]
            )
            
            # Verificar tipo de token
            token_type = payload.get("type")
            if token_type != expected_type:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail=f"Token inválido: esperado {expected_type}, obtenido {token_type}",
                    headers={"WWW-Authenticate": "Bearer"},
                )
            
            # Extraer datos
            user_id: str = payload.get("sub")
            role: str = payload.get("role")
            exp: int = payload.get("exp")
            iat: int = payload.get("iat")
            
            if user_id is None or role is None:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Token inválido: claims incompletos",
                    headers={"WWW-Authenticate": "Bearer"},
                )
            
            return TokenData(
                sub=user_id,
                role=UserRole(role),
                exp=exp,
                iat=iat
            )
            
        except jwt.ExpiredSignatureError:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token expirado",
                headers={"WWW-Authenticate": "Bearer"},
            )
        except jwt.InvalidTokenError as e:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail=f"Token inválido: {str(e)}",
                headers={"WWW-Authenticate": "Bearer"},
            )
        except ValidationError as e:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token con datos inválidos",
                headers={"WWW-Authenticate": "Bearer"},
            )
    
    def validate_refresh_token(self, refresh_token: str) -> TokenData:
        """
        Valida un refresh token
        
        Args:
            refresh_token: JWT refresh token
            
        Returns:
            TokenData con los claims del token
        """
        return self.decode_token(refresh_token, expected_type="refresh")
    
    # =========================================================================
    # TOKEN BLACKLISTING (para logout)
    # =========================================================================
    
    def create_blacklisted_token(self, token: str, expires_in: int = 3600) -> str:
        """
        Crea un token de blacklist (para logout)
        
        Args:
            token: Token a blacklishear
            expires_in: Segundos hasta que expire la blacklist
            
        Returns:
            JWT token de blacklist
        """
        claims = {
            "sub": token,  # El token original
            "type": "blacklist",
            "exp": datetime.utcnow() + timedelta(seconds=expires_in),
            "iat": datetime.utcnow(),
        }
        
        return jwt.encode(claims, self.secret_key, algorithm=self.algorithm)
    
    def is_token_blacklisted(self, blacklist_token: str, original_token: str) -> bool:
        """
        Verifica si un token está en la blacklist
        
        Args:
            blacklist_token: Token de blacklist
            original_token: Token original a verificar
            
        Returns:
            True si el token está blacklisted
        """
        try:
            payload = jwt.decode(
                blacklist_token, 
                self.secret_key, 
                algorithms=[self.algorithm]
            )
            
            if payload.get("type") != "blacklist":
                return False
            
            return payload.get("sub") == original_token
            
        except jwt.InvalidTokenError:
            return False
    
    # =========================================================================
    # HELPER METHODS
    # =========================================================================
    
    @staticmethod
    def _generate_jti() -> str:
        """Genera un JWT ID único"""
        import uuid
        return str(uuid.uuid4())
    
    def get_token_expiry_time(self) -> datetime:
        """Retorna la fecha de expiración del access token"""
        return datetime.utcnow() + timedelta(minutes=self.access_expire_minutes)
    
    def get_refresh_expiry_time(self) -> datetime:
        """Retorna la fecha de expiración del refresh token"""
        return datetime.utcnow() + timedelta(days=self.refresh_expire_days)


# Instancia global del handler de autenticación
auth_handler = AuthHandler()
