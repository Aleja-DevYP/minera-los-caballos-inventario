"""Configuración central del proyecto.

Todas las variables de entorno del sistema (base de datos, seguridad,
autenticación y entorno de ejecución) se leen desde aquí. En producción
(Render) estos valores llegan como variables de entorno; en desarrollo
se usan valores por defecto seguros para levantar el sistema en local.
"""

import os
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # Nombre del proyecto, usado solo con fines informativos (logs/Swagger).
    PROJECT_NAME: str = "Sistema de Inventario - Minera Los Caballos"

    # Cadena de conexión a la base de datos.
    # En producción se define DATABASE_URL en el servicio (Render/Supabase).
    # En local, sin variable de entorno, se usa SQLite para no depender de nada.
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./inventario.db")

    # Clave secreta para firmar los tokens JWT.
    # IMPORTANTE: el valor por defecto es solo para desarrollo local.
    # En producción define SECRET_KEY (Render puede generarla sola).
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
