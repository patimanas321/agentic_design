"""
Azure Key Vault Helper - Retrieve secrets from Azure Key Vault.

Follows ForgeLens pattern for secure secret management.
"""

import os
import logging
from typing import Optional

logger = logging.getLogger(__name__)


class KeyVaultHelper:
    """Helper for retrieving secrets from Azure Key Vault."""
    
    _client = None
    _enabled = False
    
    @classmethod
    def initialize(cls, vault_url: Optional[str] = None) -> bool:
        """
        Initialize Key Vault client.
        
        Args:
            vault_url: Azure Key Vault URL
            
        Returns:
            True if initialized, False if disabled or error
        """
        try:
            # Try to import Azure SDK
            from azure.identity import DefaultAzureCredential
            from azure.keyvault.secrets import SecretClient
            
            if not vault_url:
                vault_url = os.getenv("AZURE_KEYVAULT_URL")
            
            if not vault_url:
                logger.warning("Azure Key Vault URL not configured")
                return False
            
            # Create client with managed identity
            credential = DefaultAzureCredential()
            cls._client = SecretClient(vault_url=vault_url, credential=credential)
            cls._enabled = True
            
            logger.info(f"✓ Key Vault initialized: {vault_url}")
            return True
            
        except ImportError:
            logger.warning("Azure SDK not installed. Install with: pip install azure-identity azure-keyvault-secrets")
            return False
        except Exception as e:
            logger.warning(f"Failed to initialize Key Vault: {e}")
            return False
    
    @classmethod
    def get_secret(cls, secret_name: str) -> Optional[str]:
        """
        Get secret from Key Vault.
        
        Falls back to environment variable if Key Vault not available.
        
        Args:
            secret_name: Name of the secret
            
        Returns:
            Secret value or None if not found
        """
        # Try Key Vault first
        if cls._enabled and cls._client:
            try:
                secret = cls._client.get_secret(secret_name)
                logger.debug(f"✓ Retrieved secret from Key Vault: {secret_name}")
                return secret.value
            except Exception as e:
                logger.debug(f"Failed to get secret from Key Vault: {e}")
        
        # Fall back to environment variable
        env_key = secret_name.upper().replace("-", "_")
        value = os.getenv(env_key)
        
        if value:
            logger.debug(f"✓ Retrieved secret from environment: {secret_name}")
            return value
        
        logger.warning(f"Secret not found: {secret_name}")
        return None


# Initialize on import
KeyVaultHelper.initialize()
