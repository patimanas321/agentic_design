# 15. Azure Services on One Page

| Need | Service |
|------|---------|
| **Build agents and workflows** | Microsoft Agent Framework (MAF) |
| **Run agents** | Foundry hosted agents |
| **Run workflows** | Azure Functions |
| **Wait for days** | MAF Durable Extension |
| **Models** | Foundry Models, Model Router |
| **Shared tools** | MCP servers, Foundry Toolbox |
| **Search documents** | Azure AI Search (Foundry IQ) |
| **Queue work and absorb peaks** | Service Bus |
| **Store requests, decisions, chats** | Cosmos DB |
| **Store files** | Blob Storage |
| **Semantic cache** | Azure Managed Redis |
| **Read forms and scans** | Document Intelligence, Content Understanding |
| **Live voice** | Voice Live |
| **Hide personal data** | Azure Language PII |
| **Block attacks and harmful content** | Foundry guardrails (Content Safety) |
| **Company data-loss rules** | Microsoft Purview |
| **Front door for APIs** | API Management |
| **Sign-in and permissions** | Entra ID, Entra Agent ID |
| **Secrets for outside systems** | Key Vault |
| **Traces and alerts** | Application Insights |
| **Evaluation and attack tests** | Foundry Evaluation, AI Red Teaming Agent |

## Typical setup

```mermaid
flowchart TD
    U([User]) --> API["API Management"]
    API --> F["Azure Functions<br/>workflow"]
    F <--> SB["Service Bus"]
    F --> A["Foundry hosted agent"]
    A --> M["Model"]
    A --> S[("Azure AI Search")]
    A --> T["Tools through MCP"]
    F --> DB[("Cosmos DB")]
    F -.-> I["Application Insights"]
    A -.-> I

    classDef agent fill:#bbdefb,stroke:#1565c0,color:#000
    classDef code fill:#c8e6c9,stroke:#2e7d32,color:#000
    classDef data fill:#eeeeee,stroke:#616161,color:#000
    class A agent
    class F,T code
    class API,SB,M,S,DB,I data
```

**Build or buy?** Mention the ready-made option first: Employee Self-Service agent for IT and HR, Fabric data agent for data questions. Pilot it, and build only if it falls short.

> **Say the need first, then the service:** "I need to absorb the Monday peak, so I'd put a queue in front. In Azure, that's Service Bus."
