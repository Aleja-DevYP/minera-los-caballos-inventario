"""Configuración central del proyecto.

Todas las variables de entorno del sistema (base de datos, seguridad,
autenticación y entorno de ejecución) se leen desde aquí. En producción
(Render) estos valores llegan como variables de entorno; en desarrollo
se usan los valores por defecto.
"""

import os
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # Nombre del proyecto, usado solo con fines informativos (logs/Swagger).
    PROJECT_NAME: str = "Sistema de Inventario - Minera Los Caballos"

    # Cadena de conexión a la base de datos.
    # En desarrollo se usa SQLite local; en Render llega la URL de PostgreSQL
    # mediante la variable de entorno DATABASE_URL.
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./inventario_minero.db")

    # Clave secreta para firmar los tokens JWT.
    # IMPORTANTE: el valor por defecto es solo para desarrollo local.
    # En producción Render genera una aleatoria mediante render.yaml.
    SECRET_KEY: str = os.getenv("SECRET_KEY", "dev-only-change-me")

    # Algoritmo de firma de los tokens JWT.
    ALGORITHM: str = "HS256"

    # Tiempo de expiración del token en minutos. Son 7 días (1440*7).
    # Permite que el personal de faena no esté iniciando sesión a cada rato.
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7

    # Entorno de ejecución: "development" (local) o "production" (Render).
    ENVIRONMENT: str = os.getenv("ENVIRONMENT", "development")

    class Config:
        # Pydantic respeta el nombre exacto de las variables (mayúsculas).
        case_sensitive = True


# Instancia única de configuración usada por toda la aplicación.
settings = Settings()