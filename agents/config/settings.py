"""
Configuration Module - Azure resources and application settings.

Follows ForgeLens pattern for:
- Azure OpenAI configuration
- Azure Identity management
- Environment-specific settings
- Local development vs cloud deployment
"""

import os
import logging
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)

# Load environment variables from .env file (optional)
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    logger.debug("dotenv not installed, skipping .env loading")


class AzureConfig:
    """Azure resources configuration."""
    
    # Azure OpenAI
    AZURE_OPENAI_ENDPOINT: str = os.getenv(
        "AZURE_OPENAI_ENDPOINT",
        "https://forgelens-openai.openai.azure.com/"
    )
    AZURE_OPENAI_KEY: str = os.getenv("AZURE_OPENAI_KEY", "")
    AZURE_OPENAI_API_VERSION: str = os.getenv(
        "AZURE_OPENAI_API_VERSION",
        "2024-02-15-preview"
    )
    AZURE_OPENAI_DEPLOYMENT: str = os.getenv(
        "AZURE_OPENAI_DEPLOYMENT",
        "gpt5-mini"
    )
    
    # Azure Identity
    AZURE_TENANT_ID: str = os.getenv("AZURE_TENANT_ID", "")
    AZURE_CLIENT_ID: str = os.getenv("AZURE_CLIENT_ID", "")
    AZURE_CLIENT_SECRET: str = os.getenv("AZURE_CLIENT_SECRET", "")
    
    # Azure Key Vault
    AZURE_KEYVAULT_URL: str = os.getenv(
        "AZURE_KEYVAULT_URL",
        "https://forgelens-kv.vault.azure.net/"
    )
    
    # Azure Cosmos DB
    AZURE_COSMOS_ENDPOINT: str = os.getenv("AZURE_COSMOS_ENDPOINT", "")
    AZURE_COSMOS_KEY: str = os.getenv("AZURE_COSMOS_KEY", "")
    AZURE_COSMOS_DATABASE: str = os.getenv(
        "AZURE_COSMOS_DATABASE",
        "agent-db"
    )
    
    # Azure Service Bus
    AZURE_SERVICEBUS_CONNECTION_STRING: str = os.getenv(
        "AZURE_SERVICEBUS_CONNECTION_STRING",
        ""
    )
    
    # Application Insights
    APPINSIGHTS_INSTRUMENTATION_KEY: str = os.getenv(
        "APPINSIGHTS_INSTRUMENTATION_KEY",
        ""
    )
    
    @classmethod
    def validate(cls) -> bool:
        """Validate required Azure configuration."""
        required = [
            "AZURE_OPENAI_ENDPOINT",
            "AZURE_OPENAI_API_VERSION",
        ]
        
        missing = [key for key in required if not getattr(cls, key)]
        
        if missing:
            logger.warning(f"⚠️ Missing Azure configuration: {', '.join(missing)}")
            logger.warning("   Some features may not work. Set environment variables to enable.")
            return False
        
        logger.info("✓ Azure configuration validated")
        return True


class AppConfig:
    """Application configuration."""
    
    # Environment
    ENV: str = os.getenv("ENV", "development")
    DEBUG: bool = os.getenv("DEBUG", "true").lower() == "true"
    
    # API Settings
    API_HOST: str = os.getenv("API_HOST", "0.0.0.0")
    API_PORT: int = int(os.getenv("API_PORT", "8000"))
    
    # Logging
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    LOG_DIR: str = os.getenv("LOG_DIR", "./logs")
    
    # Course Content
    COURSE_CONTENT_DIR: str = os.getenv(
        "COURSE_CONTENT_DIR",
        str(Path(__file__).parent.parent.parent / "course_content")
    )
    
    # DevUI Settings
    DEVUI_ENABLED: bool = os.getenv("DEVUI_ENABLED", "true").lower() == "true"
    DEVUI_PORT: int = int(os.getenv("DEVUI_PORT", "8001"))
    
    # Agent Settings
    MAX_AGENT_ITERATIONS: int = int(os.getenv("MAX_AGENT_ITERATIONS", "10"))
    AGENT_TIMEOUT: int = int(os.getenv("AGENT_TIMEOUT", "300"))
    
    @classmethod
    def get_log_dir(cls) -> Path:
        """Get logging directory."""
        log_dir = Path(cls.LOG_DIR)
        log_dir.mkdir(parents=True, exist_ok=True)
        return log_dir
    
    @classmethod
    def get_course_content_dir(cls) -> Path:
        """Get course content directory."""
        return Path(cls.COURSE_CONTENT_DIR)


class Settings:
    """Combined application and Azure settings."""
    
    app = AppConfig
    azure = AzureConfig
    
    @classmethod
    def load(cls) -> bool:
        """Load and validate all settings."""
        logger.info("\n" + "="*60)
        logger.info("LOADING CONFIGURATION")
        logger.info("="*60)
        
        logger.info(f"\n📍 Environment: {cls.app.ENV}")
        logger.info(f"🔍 Debug Mode: {cls.app.DEBUG}")
        logger.info(f"📂 Course Content: {cls.app.COURSE_CONTENT_DIR}")
        
        # Validate Azure configuration
        azure_valid = cls.azure.validate()
        
        if not azure_valid and cls.app.ENV == "production":
            logger.error("✗ Azure configuration required for production")
            return False
        
        logger.info("\n✓ Configuration loaded successfully")
        return True
    
    @classmethod
    def summary(cls) -> str:
        """Get configuration summary."""
        return f"""
Configuration Summary
=====================
Environment: {cls.app.ENV}
Debug: {cls.app.DEBUG}
API: {cls.app.API_HOST}:{cls.app.API_PORT}
DevUI: {cls.app.DEVUI_ENABLED} (port {cls.app.DEVUI_PORT})
Log Level: {cls.app.LOG_LEVEL}
Azure OpenAI: {cls.azure.AZURE_OPENAI_ENDPOINT}
Deployment: {cls.azure.AZURE_OPENAI_DEPLOYMENT}
"""


# Default settings instance
settings = Settings()

# Load on import
settings.load()
