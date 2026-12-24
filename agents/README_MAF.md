# Agentic Design - Microsoft Agent Framework Implementation

A complete MAF-based multi-agent system for the Agentic Design course with 8 specialized agents for each course module.

## 🏗️ Architecture

```
┌─────────────────────────────────────────┐
│         User Interface / DevUI           │
└────────────────┬────────────────────────┘
                 │
        ┌────────▼─────────┐
        │  Agent Manager   │
        │  (Orchestrator)  │
        └────────┬─────────┘
                 │
     ┌───────────┼───────────┐
     │           │           │
  ┌──▼──┐    ┌──▼──┐    ┌───▼──┐
  │Tools│    │LLM  │    │Memory│
  └─────┘    └─────┘    └──────┘
     │           │           │
     └───────────┼───────────┘
                 │
        ┌────────▼─────────┐
        │  Azure Resources │
        │  (OpenAI, Cosmos)│
        └──────────────────┘
```

## 🤖 Agent Modules

| Module | Agent | Focus |
|--------|-------|-------|
| 1 | **Fundamentals Agent** | Agent architecture, reasoning frameworks, ReAct |
| 2 | **Trustworthiness Agent** | AI safety, guardrails, human oversight |
| 3 | **MACRS Agent** | Multi-agent conversational systems, feedback |
| 4 | **EUREKA Agent** | Reward learning, reinforcement learning |
| 5 | **Web Agents Expert** | WebVoyager, multimodal web navigation |
| 6 | **Multimodal Agent** | Vision-language models, content generation |
| 7 | **Pipelines Agent** | Complex orchestration, system design |
| 8 | **Applications Agent** | Real-world applications, deployment |

## 📋 Project Structure

```
agents/
├── agent_registry.py           # Central agent identities
├── base_agent.py               # MAF base class for all agents
├── config/
│   ├── __init__.py
│   ├── settings.py             # Azure config and app settings
│   └── keyvault.py             # Azure Key Vault helper
├── agents/
│   ├── __init__.py
│   ├── 01_fundamentals/
│   │   ├── __init__.py
│   │   ├── agent.py            # FundamentalsAgent implementation
│   │   └── prompt.md           # System instructions
│   ├── 02_trustworthiness/
│   │   ├── __init__.py
│   │   ├── agent.py
│   │   └── prompt.md
│   ├── 03_macrs/
│   ├── 04_eureka/
│   ├── 05_web_agents/
│   ├── 06_multimodal/
│   ├── 07_pipelines/
│   └── 08_applications/
├── services/
│   ├── __init__.py
│   ├── agent_manager.py        # Manage agents, routing, orchestration
│   └── course_tools.py         # Shared tools (search, generate, etc.)
├── main_maf.py                 # Entry point
├── requirements_maf.txt        # Dependencies
└── README_MAF.md              # This file
```

## 🚀 Quick Start

### 1. Install Dependencies

```bash
cd agents
pip install -r requirements_maf.txt
```

### 2. Configure Azure (Optional)

Create a `.env` file in the `agents/` directory:

```env
# Azure OpenAI
AZURE_OPENAI_ENDPOINT=https://forgelens-openai.openai.azure.com/
AZURE_OPENAI_API_VERSION=2024-02-15-preview
AZURE_OPENAI_DEPLOYMENT=gpt5-mini

# Azure Identity
AZURE_TENANT_ID=your-tenant-id
AZURE_CLIENT_ID=your-client-id
AZURE_CLIENT_SECRET=your-secret

# Application
ENV=development
DEBUG=true
```

### 3. Run the System

```bash
# Start with DevUI
python main_maf.py

# Run demo
python main_maf.py --demo

# Run without DevUI
python main_maf.py --no-devui

# Debug mode
python main_maf.py --debug
```

### 4. Access the System

- **DevUI Interface**: http://localhost:8001
- **REST API**: http://localhost:8000
- **Logs**: `./logs/`

## 💻 Usage Examples

### Python API

```python
from services import get_agent_manager
from agent_registry import AgentID

# Get agent manager
manager = get_agent_manager()

# Route request to Fundamentals Agent
response = manager.route_request(
    AgentID.FUNDAMENTALS,
    "What is the ReAct framework?"
)
print(response)

# Route to MACRS Agent
response = manager.route_request(
    AgentID.MACRS,
    "How do I design a multi-agent system?"
)

# Get agent statistics
stats = manager.get_agent_stats(AgentID.FUNDAMENTALS)
print(stats)

# List all agents
agents = manager.list_module_agents()
for agent in agents:
    print(f"{agent.module_number}. {agent.display_name}")
```

### REST API

```bash
# Query an agent
curl -X POST http://localhost:8000/agent/fundamentals \
  -H "Content-Type: application/json" \
  -d '{"query": "What is ReAct?"}'

# Get agent status
curl http://localhost:8000/status

# List agents
curl http://localhost:8000/agents
```

## 🛠️ Creating Custom Agents

Extend `SpecializedAgent` to create new agents:

```python
from base_agent import SpecializedAgent, AgentConfig, create_tool

class MyAgent(SpecializedAgent):
    def __init__(self):
        config = AgentConfig(
            agent_id="agent-myagent",
            display_name="My Custom Agent",
            description="Does something cool",
        )
        super().__init__(config, module_number=99, module_name="CUSTOM")
        self.tools = self._register_tools()
    
    def _register_tools(self):
        return {
            "my_tool": create_tool(
                name="my_tool",
                description="Does something",
                callable_func=self._my_tool_impl,
            )
        }
    
    def get_tools(self):
        return self.tools
    
    def process_request(self, request, context=None):
        # Your custom logic here
        return f"Processed: {request}"
    
    def _my_tool_impl(self):
        return "Tool result"
```

## 📊 Agent Capabilities

Each agent has:

- **System Prompt**: Loaded from `prompt.md` file
- **Tools**: Specialized tools for the domain
- **State Management**: Tracks interactions and metrics
- **Child Agents**: Can delegate to other agents
- **Telemetry**: Logs requests and performance
- **Course Content**: Access to module materials

### Tool Pattern

```python
tool = create_tool(
    name="explain_concept",
    description="Explain a concept",
    callable_func=lambda concept: f"Explanation of {concept}",
    schema={
        "type": "object",
        "properties": {
            "concept": {"type": "string"}
        },
        "required": ["concept"],
    }
)
```

## 🔌 Services

### AgentManager

Manages agent lifecycle and routing:

```python
from services import get_agent_manager

manager = get_agent_manager()

# Route requests
response = manager.route_request(agent_id, request, context)

# Get agent
agent = manager.get_agent(agent_id)

# List agents
agents = manager.list_module_agents()

# Get status
status = manager.get_status()
```

### CourseTools

Shared tools for all agents:

```python
from services import get_course_tools

tools = get_course_tools()

# Search course content
results = tools.search_content("ReAct framework")

# Get module content
content = tools.get_module_content(1)

# Generate interview questions
question = tools.generate_interview_question("Agent Design")

# Create diagrams
diagram = tools.create_architecture_diagram("My System")

# Get learning paths
path = tools.get_learning_path("Reinforcement Learning")
```

## ⚙️ Configuration

Settings are loaded from:

1. Environment variables
2. `.env` file
3. Default values

### App Settings

```python
from config import settings

# App config
settings.app.ENV              # "development" or "production"
settings.app.DEBUG            # Debug mode
settings.app.API_PORT         # API port (default: 8000)
settings.app.DEVUI_PORT       # DevUI port (default: 8001)
settings.app.LOG_LEVEL        # Logging level
settings.app.COURSE_CONTENT_DIR  # Path to course materials

# Azure config
settings.azure.AZURE_OPENAI_ENDPOINT
settings.azure.AZURE_OPENAI_API_VERSION
settings.azure.AZURE_OPENAI_DEPLOYMENT
```

## 📚 Course Content Integration

The system automatically loads course content from `/course_content/`:

```
course_content/
├── INDEX.md
├── MODULE_1_FUNDAMENTALS/
│   ├── 01_Agent_Foundations.md
│   ├── 02_ReAct_Framework.md
│   └── ...
├── MODULE_2_TRUSTWORTHINESS/
│   └── ...
└── ...
```

Agents can access this content via:

```python
# Load module content
content = agent.load_course_content()

# Search for specific topics
results = get_course_tools().search_content("topic", module=1)
```

## 🧪 Testing

Run tests with:

```bash
pytest tests/
pytest tests/ -v
pytest tests/test_agents.py -v
```

## 📊 Monitoring

Access logs and metrics:

```bash
# View logs
tail -f logs/agents_*.log

# Get system status
curl http://localhost:8000/status

# Get agent stats
curl http://localhost:8000/agents/fundamentals/stats
```

## 🔒 Security

- **Azure Identity**: Uses managed identity or credentials
- **Key Vault**: Secrets retrieved from Azure Key Vault
- **Environment Variables**: Sensitive config from `.env`
- **HTTPS**: All Azure communications encrypted

## 🚀 Deployment

### Local Development

```bash
python main_maf.py --debug
```

### Production (Azure)

```bash
# Configure Azure resources
export AZURE_TENANT_ID=...
export AZURE_CLIENT_ID=...
export AZURE_CLIENT_SECRET=...

# Run
export ENV=production
python main_maf.py
```

### Docker

```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements_maf.txt .
RUN pip install -r requirements_maf.txt
COPY . .
CMD ["python", "main_maf.py"]
```

## 📖 Documentation

Each agent has comprehensive documentation:

- `prompt.md`: System instructions and capabilities
- Docstrings: Explain methods and parameters
- Examples: Usage patterns and best practices

## 🤝 Contributing

To add a new agent:

1. Create a new directory: `agents/0X_name/`
2. Create `agent.py` with your agent class
3. Create `prompt.md` with instructions
4. Add to `agent_registry.py`
5. Update `agents/__init__.py`

## 📝 License

This implementation is part of the Agentic Design course.

## 🎯 Key Features

✅ **8 Specialized Agents** - One for each course module
✅ **MAF Framework** - Microsoft Agent Framework integration
✅ **Azure Integration** - OpenAI, Cosmos, Key Vault, Service Bus
✅ **Tool System** - Powerful tool definitions and execution
✅ **State Management** - Tracks agent interactions and metrics
✅ **Multi-Agent Coordination** - Agents can delegate to each other
✅ **Course Content** - Integrated access to learning materials
✅ **DevUI** - Web interface for testing and monitoring
✅ **REST API** - Full API for integration
✅ **Production Ready** - Logging, monitoring, error handling

## 🆘 Troubleshooting

### Agents not responding

```bash
# Check logs
tail -f logs/agents_*.log

# Run with debug
python main_maf.py --debug
```

### Azure connection issues

```bash
# Verify credentials
echo $AZURE_OPENAI_ENDPOINT
echo $AZURE_CLIENT_ID

# Check Key Vault
az keyvault secret list --vault-name forgelens-kv
```

### Course content not loading

```bash
# Check path
ls -la course_content/

# Verify settings
python -c "from config import settings; print(settings.app.COURSE_CONTENT_DIR)"
```

---

**Happy Agenting! 🚀**
