# 🔷 Azure Integration for EUREKA Pipeline with MAF

Integrate Azure resources with the EUREKA pipeline for scalable, enterprise-ready deployment.

## 📋 Overview

This guide shows how to use Azure services with the EUREKA pipeline:

- **Azure OpenAI** - LLM for reward generation and analysis
- **Azure Container Instances** - Run pipeline in containers
- **Azure Blob Storage** - Store artifacts and leaderboards
- **Azure Cosmos DB** - Track iteration history
- **Azure Monitor** - Logging and telemetry
- **Azure App Service** - Deploy as web service

## 🏗️ Azure Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     EUREKA Pipeline on Azure               │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  ┌────────────────────────────────────────────────────┐    │
│  │  Azure Container Instances / App Service           │    │
│  │                                                    │    │
│  │  ┌────────────────────────────────────────────┐  │    │
│  │  │  EUREKA Pipeline (Agents + Executors)      │  │    │
│  │  │  - SetupExecutor                           │  │    │
│  │  │  - RewardLoopExecutor                      │  │    │
│  │  │  - Evaluation & Selection                  │  │    │
│  │  └────────────────────────────────────────────┘  │    │
│  │                                                    │    │
│  └───────┬──────────────────┬──────────────┬────────┘    │
│          │                  │              │              │
│    ┌─────▼──────┐    ┌──────▼─────┐  ┌────▼─────┐      │
│    │   Azure    │    │   Azure    │  │  Azure   │      │
│    │   OpenAI   │    │    Blob    │  │  Cosmos  │      │
│    │            │    │  Storage   │  │    DB    │      │
│    │ (LLM Calls)│    │(Artifacts) │  │(History) │      │
│    └────────────┘    └────────────┘  └──────────┘      │
│                                                             │
│    ┌───────────────────────────────────────────────────┐  │
│    │         Azure Monitor & Application Insights       │  │
│    │  - Logging, Metrics, Tracing                       │  │
│    └───────────────────────────────────────────────────┘  │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

## 🔧 Setup Requirements

### Prerequisites

1. Azure subscription
2. Azure CLI (`az` command)
3. Python 3.8+
4. Git

### Required Azure Resources

Create the following (or use scripts provided):

```bash
# Create resource group
az group create --name eureka-rg --location eastus

# Create Azure OpenAI
az cognitiveservices account create \
  --name eureka-openai \
  --resource-group eureka-rg \
  --kind OpenAI \
  --sku s0 \
  --location eastus

# Create Azure Storage Account
az storage account create \
  --name eurekastorage \
  --resource-group eureka-rg \
  --location eastus

# Create Cosmos DB (optional, for iteration tracking)
az cosmosdb create \
  --name eureka-cosmos \
  --resource-group eureka-rg
```

## 🌍 Environment Variables

Create `.env` file with Azure resources:

```env
# Azure OpenAI Configuration
AZURE_OPENAI_ENDPOINT=https://eureka-openai.openai.azure.com/
AZURE_OPENAI_API_KEY=your-api-key-here
AZURE_OPENAI_DEPLOYMENT=gpt-4o-mini
AZURE_OPENAI_API_VERSION=2025-04-01-preview

# Azure Storage Configuration
AZURE_STORAGE_ACCOUNT_NAME=eurekastorage
AZURE_STORAGE_ACCOUNT_KEY=your-storage-key-here
AZURE_STORAGE_CONTAINER=eureka-artifacts

# Azure Cosmos DB (optional)
AZURE_COSMOS_CONNECTION_STRING=your-connection-string

# Azure Monitor (optional)
APPLICATIONINSIGHTS_CONNECTION_STRING=your-insights-key

# Application Configuration
ENVIRONMENT=production
LOG_LEVEL=INFO
```

## 📦 Installation

### 1. Install Azure Dependencies

Update `agents/requirements.txt`:

```
# Core agent framework
agent-framework[azure,devui]==1.0.0b260130

# Azure SDK
azure-identity>=1.19.0
azure-storage-blob>=12.19.0
azure-cosmos>=4.9.0
azure-monitor-opentelemetry>=1.0.0

# Other
httpx>=0.27.0
pydantic>=2.0.0
python-dotenv>=1.0.0
uvicorn>=0.27.0
```

### 2. Install

```bash
cd agents
pip install -r requirements.txt
```

## 💻 Code Integration

### 1. Azure OpenAI Client

Create `agents/services/azure_client.py`:

```python
"""Azure OpenAI client initialization."""

import os
from azure.identity import DefaultAzureCredential
from agent_framework.azure import AzureOpenAIResponsesClient

def get_azure_openai_client() -> AzureOpenAIResponsesClient:
    """Create authenticated Azure OpenAI client."""
    
    endpoint = os.environ.get("AZURE_OPENAI_ENDPOINT")
    api_key = os.environ.get("AZURE_OPENAI_API_KEY")
    deployment = os.environ.get("AZURE_OPENAI_DEPLOYMENT", "gpt-4o-mini")
    api_version = os.environ.get("AZURE_OPENAI_API_VERSION", "2025-04-01-preview")
    
    if api_key:
        # Use API key authentication
        client = AzureOpenAIResponsesClient(
            endpoint=endpoint,
            credential=api_key,
            deployment_id=deployment,
            api_version=api_version,
        )
    else:
        # Use DefaultAzureCredential (managed identity in Azure)
        client = AzureOpenAIResponsesClient(
            endpoint=endpoint,
            credential=DefaultAzureCredential(),
            deployment_id=deployment,
            api_version=api_version,
        )
    
    return client
```

### 2. Azure Blob Storage Integration

Create `agents/services/azure_storage.py`:

```python
"""Azure Blob Storage integration for artifact management."""

import os
from azure.storage.blob import BlobServiceClient

class AzureArtifactManager:
    """Manage EUREKA artifacts in Azure Blob Storage."""
    
    def __init__(self):
        account_name = os.environ.get("AZURE_STORAGE_ACCOUNT_NAME")
        account_key = os.environ.get("AZURE_STORAGE_ACCOUNT_KEY")
        container_name = os.environ.get("AZURE_STORAGE_CONTAINER", "eureka-artifacts")
        
        connection_string = f"DefaultEndpointsProtocol=https;AccountName={account_name};AccountKey={account_key};EndpointSuffix=core.windows.net"
        
        self.client = BlobServiceClient.from_connection_string(connection_string)
        self.container = self.client.get_container_client(container_name)
    
    def upload_artifact(self, local_path: str, blob_name: str) -> str:
        """Upload artifact to Blob Storage."""
        with open(local_path, "rb") as data:
            self.container.upload_blob(blob_name, data, overwrite=True)
        return f"Uploaded: {blob_name}"
    
    def upload_leaderboard(self, leaderboard_path: str, run_id: str) -> str:
        """Upload leaderboard CSV."""
        blob_name = f"leaderboards/{run_id}/leaderboard.csv"
        return self.upload_artifact(leaderboard_path, blob_name)
    
    def download_artifact(self, blob_name: str, local_path: str) -> None:
        """Download artifact from Blob Storage."""
        blob = self.container.get_blob_client(blob_name)
        with open(local_path, "wb") as file:
            file.write(blob.download_blob().readall())
    
    def list_artifacts(self, prefix: str = "") -> list:
        """List artifacts in storage."""
        blobs = self.container.list_blobs(name_starts_with=prefix)
        return [blob.name for blob in blobs]
```

### 3. Update Main Entry Point

Modify `agents/main.py` to use Azure resources:

```python
"""
Main entry point with Azure integration.
"""

import sys
import os
import logging
from pathlib import Path
from datetime import datetime
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Add agents directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'agents'))

from config.settings import load_all_configs
from config.models import WorkflowState
from executors.setup import SetupExecutor
from tools.utils import setup_logging
from services.azure_client import get_azure_openai_client
from services.azure_storage import AzureArtifactManager

def main():
    """Main pipeline with Azure integration."""
    
    # Setup logging
    logger = setup_logging(log_dir="./logs", level="INFO")
    
    logger.info("=" * 80)
    logger.info("🚀 EUREKA PIPELINE WITH AZURE INTEGRATION")
    logger.info("=" * 80)
    
    try:
        # Initialize Azure clients
        logger.info("\nInitializing Azure clients...")
        
        # Azure OpenAI
        openai_client = get_azure_openai_client()
        logger.info("✓ Azure OpenAI client ready")
        
        # Azure Storage
        artifact_manager = AzureArtifactManager()
        logger.info("✓ Azure Blob Storage client ready")
        
        # Setup Phase
        logger.info("\n" + "=" * 80)
        logger.info("PHASE 1: SETUP")
        logger.info("=" * 80)
        
        setup_executor = SetupExecutor(config_dir="./agents/config")
        workflow_state = setup_executor.execute()
        
        # Upload metadata to Azure
        metadata_file = f"{workflow_state.artifacts['run_dir']}/run_metadata.json"
        blob_path = f"runs/{workflow_state.run_metadata.run_id}/metadata.json"
        artifact_manager.upload_artifact(metadata_file, blob_path)
        logger.info(f"✓ Metadata uploaded to Azure: {blob_path}")
        
        logger.info("\n" + "=" * 80)
        logger.info("✓ SETUP COMPLETE")
        logger.info("=" * 80)
        logger.info(f"\nRun Details:")
        logger.info(f"  Run ID: {workflow_state.run_metadata.run_id}")
        logger.info(f"  Local Dir: {workflow_state.run_metadata.artifacts_dir}")
        logger.info(f"  Azure Location: runs/{workflow_state.run_metadata.run_id}/")
        
        return 0
        
    except Exception as e:
        logger.error(f"\n✗ Pipeline failed: {e}", exc_info=True)
        return 1

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
```

### 4. Azure Monitor Integration

Create `agents/services/azure_telemetry.py`:

```python
"""Azure Monitor and Application Insights integration."""

import os
import logging
from azure.monitor.opentelemetry import configure_azure_monitor

def setup_azure_monitor():
    """Configure Azure Monitor for telemetry."""
    
    connection_string = os.environ.get("APPLICATIONINSIGHTS_CONNECTION_STRING")
    
    if connection_string:
        configure_azure_monitor(connection_string=connection_string)
        logger = logging.getLogger(__name__)
        logger.info("✓ Azure Monitor configured")

# Call at startup
setup_azure_monitor()
```

## 🚀 Deployment Options

### Option 1: Azure Container Instances

Create `Dockerfile`:

```dockerfile
FROM python:3.9-slim

WORKDIR /app

COPY agents/requirements.txt .
RUN pip install -r requirements.txt

COPY agents/ ./agents/

ENV PYTHONUNBUFFERED=1
ENV ENVIRONMENT=production

CMD ["python", "agents/main.py"]
```

Deploy:

```bash
# Build image
docker build -t eureka-pipeline:latest .

# Push to ACR
az acr build --registry eurekacr --image eureka-pipeline:latest .

# Run in ACI
az container create \
  --resource-group eureka-rg \
  --name eureka-pipeline \
  --image eurekacr.azurecr.io/eureka-pipeline:latest \
  --environment-variables AZURE_OPENAI_ENDPOINT=... AZURE_OPENAI_API_KEY=...
```

### Option 2: Azure App Service

Create `app.py` (Flask wrapper):

```python
from flask import Flask, jsonify
from main import main

app = Flask(__name__)

@app.route('/pipeline/run', methods=['POST'])
def run_pipeline():
    """Trigger pipeline run."""
    try:
        exit_code = main()
        return jsonify({"status": "success" if exit_code == 0 else "failed"})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/health', methods=['GET'])
def health():
    """Health check."""
    return jsonify({"status": "healthy"})

if __name__ == "__main__":
    app.run()
```

Deploy to App Service:

```bash
# Create App Service Plan
az appservice plan create \
  --name eureka-plan \
  --resource-group eureka-rg \
  --sku B2

# Create Web App
az webapp create \
  --resource-group eureka-rg \
  --plan eureka-plan \
  --name eureka-app

# Configure deployment
az webapp up \
  --resource-group eureka-rg \
  --name eureka-app \
  --runtime "PYTHON:3.9"
```

## 📊 Monitoring & Logs

### View Logs

```bash
# Stream logs from Container Instances
az container logs --resource-group eureka-rg --name eureka-pipeline --follow

# Stream logs from App Service
az webapp log tail --resource-group eureka-rg --name eureka-app

# View Application Insights
az monitor app-insights component show \
  --app eureka-insights \
  --resource-group eureka-rg
```

### Metrics

Monitor in Azure Portal:

1. **Azure OpenAI**: Token usage, latency, error rate
2. **Blob Storage**: Upload/download operations, storage size
3. **Cosmos DB**: Request units, latency
4. **Application Insights**: CPU, memory, response time

## 🔐 Security Best Practices

1. **Use Managed Identity** in Azure (instead of API keys)
   ```python
   credential = DefaultAzureCredential()
   ```

2. **Store secrets in Key Vault**
   ```python
   from azure.keyvault.secrets import SecretClient
   
   vault_url = "https://eureka-kv.vault.azure.net"
   client = SecretClient(vault_url=vault_url, credential=credential)
   secret = client.get_secret("openai-api-key")
   ```

3. **Enable network security**
   - Private endpoints for storage
   - Network security groups
   - Firewall rules

4. **Enable audit logging**
   ```bash
   az storage account logging update \
     --account-name eurekastorage \
     --log d --retention 30
   ```

## 📈 Scaling Considerations

### For Large-Scale Runs

1. **Increase Container Instances resources**
   ```bash
   az container create \
     --cpu 4 --memory 8
   ```

2. **Use Batch Processing**
   - Distribute candidate evaluation across multiple instances
   - Use Azure Batch for parallel PPO training

3. **Enable Caching**
   - Cache LLM responses
   - Reuse environment instances

4. **Monitor Costs**
   - Track OpenAI token usage
   - Monitor storage growth
   - Set budget alerts

## 🧪 Testing Azure Integration

```bash
# Test Azure clients
python3 -c "
from services.azure_client import get_azure_openai_client
from services.azure_storage import AzureArtifactManager

client = get_azure_openai_client()
print('✓ Azure OpenAI client works')

storage = AzureArtifactManager()
print('✓ Azure Storage client works')
"
```

## 📚 References

- [Microsoft Agent Framework Azure Integration](https://learn.microsoft.com/en-us/agent-framework/integrations/by-provider/azure/)
- [Azure OpenAI Service](https://learn.microsoft.com/en-us/azure/ai-services/openai/)
- [Azure Blob Storage](https://learn.microsoft.com/en-us/azure/storage/blobs/)
- [Azure Monitor](https://learn.microsoft.com/en-us/azure/azure-monitor/)
- [ForgeLens Azure Implementation](https://github.com/patimanas321/ForgeLens) (reference)

---

**Next Steps**:

1. Create Azure resources using scripts above
2. Update `.env` with Azure endpoints
3. Install Azure dependencies: `pip install -r requirements.txt`
4. Test Azure clients
5. Deploy using Container Instances or App Service

Happy deploying! 🚀
