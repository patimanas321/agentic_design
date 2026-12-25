# Module 2: 🛡️ Building Trustworthy Agents

## 🎯 Why Trust Matters

As agents take on increasingly important tasks—hiring recommendations, medical advice, financial decisions, safety-critical operations—**trust becomes essential**. A trustworthy agent is one that users and stakeholders can rely on to act in their interests, explain its reasoning, acknowledge uncertainties, and avoid causing harm.

> **Core Principle**: Building trust isn't about making agents *seem* trustworthy; it's about making them *actually* trustworthy. This requires technical safeguards, transparent design, human oversight, and demonstrated reliability.

In Azure and MAF environments, trust is built through **platform features** (Content Safety, monitoring, logging), **architectural patterns** (guardrails, oversight, isolation), and **governance** (compliance, auditing, permissions).

---

## 🏗️ The Trust Framework

Trust in agents has several dimensions:

| Trust Dimension | Definition | Azure Tooling |
|---|---|---|
| **🧠 Capability Trust** | Does the agent have correct skills/tools? | MAF Skills, Tool Definitions, Function Calling |
| **🔄 Reliability Trust** | Consistent results, error handling, recovery | Azure Monitor, Application Insights, Circuit Breakers |
| **🔒 Safety Trust** | Avoids harmful outputs, content filtering | Azure AI Content Safety, Jailbreak Detection |
| **📖 Transparency Trust** | Explains reasoning, shows work | MAF Message History, Audit Logs, Tracing |
| **🎯 Value Alignment** | Optimizes for intended goals, not exploitable ones | Responsible AI, Impact Assessments, Human Feedback |

---

## 🛡️ Guardrails and Constraints

**Guardrails** are rules that prevent agents from taking harmful actions. They're the foundation of safety.

### In Azure & MAF

| Guardrail Type | Function | Azure Implementation |
|---|---|---|
| **Input Guardrails** | Validate & sanitize requests | Azure AI Content Safety (jailbreak detection) |
| **Capability Guardrails** | Limit agent capabilities | MAF Tool Access Control, Role-Based Tool Selection |
| **Output Guardrails** | Filter harmful outputs | Azure AI Content Safety (hate, violence, sexual, self-harm) |
| **Process Guardrails** | Enforce required steps | Approval workflows, session validation |

**Example: Combining Azure Content Safety with MAF**:

```python
from azure.ai.contentsafety import ContentSafetyClient
from azure.core.credentials import AzureKeyCredential
from agent_framework import Agent

class SafeAgent:
    def __init__(self, maf_agent: Agent, content_safety_client: ContentSafetyClient):
        self.agent = maf_agent
        self.safety_client = content_safety_client
    
    async def run(self, goal: str) -> str:
        # 1. Input check: Is the request safe?
        input_result = self.safety_client.analyze_text(goal)
        if input_result.hate_result.severity > 2:
            raise ValueError("Input contains prohibited content")
        
        # 2. Run agent with MAF
        result = await self.agent.run(goal)
        
        # 3. Output check: Is the response safe?
        output_result = self.safety_client.analyze_text(result)
        if output_result.violence_result.severity > 1:
            # Log and filter the output
            return "I cannot provide that response."
        
        return result
```

**Best Practices**:
- Use Azure AI Content Safety for automatic filtering
- Chain guardrails: input → process → output
- Log all guardrail violations for audit trails
- Escalate high-risk violations to humans

---

## 👁️ Human Oversight Mechanisms

Agents should include mechanisms for human review. Different scenarios require different approaches:

### In Azure & MAF

| Oversight Type | When Used | Azure + MAF Implementation |
|---|---|---|
| **Before Execution** | High-impact decisions | Approval workflows, manual activation |
| **After Execution** | Audit trail creation | Application Insights logging, audit storage |
| **During Execution** | Extended tasks | MAF message history, session monitoring |
| **Audit & Appeal** | Error correction | Complete transcript access, compliance reports |

**Example: HITL (Human-In-The-Loop) with MAF + Azure**:

```python
from azure.storage.blob import BlobClient
from agent_framework import Agent

class HumanApprovedAgent:
    def __init__(self, maf_agent: Agent, approval_queue: str):
        self.agent = maf_agent
        self.approval_queue = approval_queue  # Topic or queue service
        self.audit_storage = None  # Azure Blob Storage
    
    async def run_high_impact(self, goal: str, risk_level: str) -> dict:
        """Execute only after human approval for high-risk tasks"""
        
        if risk_level == "high":
            # Request human approval
            approval_id = await self._request_approval(goal)
            if not approval_id:
                return {"status": "rejected", "reason": "Human did not approve"}
        
        # Execute agent
        result = await self.agent.run(goal)
        
        # Log to Application Insights + audit storage
        await self._audit_log(goal, result, risk_level)
        
        return {"status": "success", "result": result}
    
    async def _request_approval(self, goal: str) -> str:
        """Send to approval queue (Service Bus, Event Hub, etc)"""
        # In production: integrate with Azure Service Bus or approval service
        print(f"[APPROVAL NEEDED] {goal}")
        return "approval_12345"  # Placeholder
    
    async def _audit_log(self, goal: str, result: str, risk: str):
        """Log execution to audit storage"""
        # Upload to Azure Blob Storage for compliance
        pass
```

**Best Practices**:
- Use MAF's full message history for audit trails
- Route high-impact decisions through approval workflows
- Log to Azure Application Insights for monitoring
- Archive to blob storage for compliance/auditing

---

## 📢 Transparency and Explainability

Users trust agents more when they understand their reasoning. This is critical for adoption and compliance.

### How MAF Provides Transparency

| Element | MAF Feature | Benefit |
|---|---|---|
| **Message History** | Complete conversation preserved | Audit trails, explainability |
| **Tool Calls** | Every function/tool logged | Shows work, traceability |
| **Reasoning Steps** | Each agent message is a step | Understand decision process |
| **Confidence Signals** | Model scores, alternatives considered | Transparency about uncertainty |

**Example: Extracting Reasoning from MAF**:

```python
from agent_framework import Agent

class ExplainableAgent:
    def __init__(self, maf_agent: Agent):
        self.agent = maf_agent
    
    async def run_and_explain(self, goal: str) -> dict:
        """Execute and extract reasoning chain"""
        
        # Execute agent
        result = await self.agent.run(goal)
        
        # MAF preserves all messages automatically
        messages = await self.agent.get_messages()
        
        return {
            "answer": result,
            "reasoning": self._extract_steps(messages),
            "tools_used": self._extract_tools(messages),
            "confidence": self._extract_confidence(messages)
        }
    
    def _extract_steps(self, messages: list) -> list:
        """Extract step-by-step reasoning"""
        steps = []
        for msg in messages:
            if msg.role == "assistant":
                steps.append(msg.content)
        return steps
    
    def _extract_tools(self, messages: list) -> list:
        """Show which tools were invoked and results"""
        tools = []
        for msg in messages:
            if hasattr(msg, 'tool_calls'):
                for tool in msg.tool_calls:
                    tools.append({"name": tool.function.name, "result": tool.result})
        return tools
    
    def _extract_confidence(self, messages: list) -> str:
        """Infer confidence from reasoning quality"""
        # Check for hedging language, alternatives considered, etc.
        return "High"
```

**Best Practices**:
- Always expose the full message history
- Document which tools were used and their results
- Show alternatives that were considered and rejected
- Include confidence levels explicitly

---

## 📊 Monitoring and Observability

Trustworthy systems require visibility into what's happening. Azure provides comprehensive monitoring:

### Azure AI Foundry Monitoring

| Tool | Purpose | Key Metrics |
|---|---|---|
| **Application Insights** | Performance & errors | Latency, failure rate, exceptions |
| **Azure Monitor** | Infrastructure health | Resource usage, availability |
| **Responsible AI Dashboard** | Model fairness & harms | Bias, errors, coverage gaps |
| **Trace Logs** | Full execution history | Tool calls, model outputs, errors |

**Example: Monitoring MAF Agents with Application Insights**:

```python
from azure.monitor.opentelemetry import AzureMonitorTracer
from agent_framework import Agent

class MonitoredAgent:
    def __init__(self, maf_agent: Agent, tracer: AzureMonitorTracer):
        self.agent = maf_agent
        self.tracer = tracer
    
    async def run_with_monitoring(self, goal: str) -> str:
        with self.tracer.start_as_current_span("agent_execution") as span:
            span.set_attribute("goal", goal)
            span.set_attribute("agent_name", self.agent.name)
            
            try:
                result = await self.agent.run(goal)
                span.set_attribute("success", True)
                span.set_attribute("result_length", len(result))
                return result
            except Exception as e:
                span.set_attribute("error", str(e))
                span.set_attribute("success", False)
                raise
```

**Best Practices**:
- Track request latency by agent/task type
- Monitor for content safety violations
- Alert on unusual patterns (rate spikes, error increases)
- Use trace logs for debugging and compliance audits

---

## 🔐 Security Considerations

**Trustworthy agents must resist misuse.** In Azure environments, use platform security features:

| Security Threat | Mitigation Strategy | Azure Implementation |
|---|---|---|
| **Prompt Injection** | Input validation, guardrails | Azure AI Content Safety + custom rules |
| **Data Leakage** | Access control, encryption | Azure Key Vault, role-based access |
| **Unauthorized Use** | Authentication & authorization | Azure AD, managed identities |
| **Jailbreaking** | Safety filters | Azure AI Content Safety jailbreak detection |

**Example: Secure MAF Agent with Azure AD**:

```python
from azure.identity import DefaultAzureCredential
from azure.keyvault.secrets import SecretClient
from agent_framework import Agent

class SecureAgent:
    def __init__(self, maf_agent: Agent):
        self.agent = maf_agent
        
        # Use Azure AD for identity
        credentials = DefaultAzureCredential()
        
        # Get secrets from Azure Key Vault
        vault_url = "https://your-vault.vault.azure.net/"
        secret_client = SecretClient(vault_url, credentials)
        self.api_key = secret_client.get_secret("agent-api-key").value
    
    async def run_secure(self, goal: str, user_id: str) -> str:
        """Execute agent with security checks"""
        
        # Verify user identity (Azure AD token)
        if not self._verify_user(user_id):
            raise PermissionError("User not authenticated")
        
        # Check authorization (can this user run agents?)
        if not self._is_authorized(user_id):
            raise PermissionError("User not authorized")
        
        # Execute agent
        result = await self.agent.run(goal)
        
        return result
    
    def _verify_user(self, user_id: str) -> bool:
        """Verify Azure AD token"""
        # In production: validate token with Azure AD
        return True
    
    def _is_authorized(self, user_id: str) -> bool:
        """Check RBAC permissions"""
        # In production: check Azure AD groups/roles
        return True
```

**Best Practices**:
- Use Azure AD for authentication, not custom tokens
- Store secrets in Azure Key Vault, never in code
- Enable content safety checks for all inputs/outputs
- Use managed identities for service-to-service auth
- Enable audit logging for all agent executions

---

## 🏃 Deployment and Governance in Azure AI Foundry

Trust must be maintained in production. Azure AI Foundry provides governance tools:

### Deployment Checklist

- **☐ Content Safety**: Enable all filters (hate, violence, sexual, self-harm)
- **☐ Access Control**: Set up role-based access (admin, developer, viewer)
- **☐ Monitoring**: Enable Application Insights, set up alerts
- **☐ Audit Logging**: Enable all audit trails in Azure AD
- **☐ Approval Workflows**: Configure HITL for high-risk operations
- **☐ Documentation**: Document agent capabilities, limitations, and guardrails
- **☐ Testing**: Run test scenarios including adversarial inputs
- **☐ Responsible AI**: Review fairness, transparency, and accountability

**Deployment Pattern**:

```
1. Dev Environment (testing guardrails)
        ↓
2. Staging (content safety enabled, monitoring on)
        ↓
3. Production (full governance, approval workflows, audit logging)
```

---

## 🎓 Trust in Interviews

**Common questions and how to address them:**

**Q: How do you ensure your agent doesn't generate harmful content?**
- Multi-layer approach: input validation → process guardrails → output filtering
- Use Azure AI Content Safety for automatic detection
- Implement HITL for uncertain/high-risk cases

**Q: What if an agent makes a mistake?**
- Full audit trail (MAF message history) enables root cause analysis
- Human oversight mechanisms allow correction
- Feedback loops improve performance over time

**Q: How do you handle compliance requirements?**
- Complete message history for auditing
- Role-based access control via Azure AD
- Approval workflows for regulated operations
- Compliance reports from Application Insights

**Q: How transparent are your agents?**
- Full reasoning chain from MAF message history
- Tool calls and results logged
- Confidence levels explicitly tracked
- Users can request explanations anytime

---

## ✅ Key Takeaways

✅ **Trust has multiple dimensions**: Capability, reliability, safety, transparency, alignment

✅ **Use Azure services**: Content Safety (filtering), Key Vault (secrets), AD (auth), Insights (monitoring)

✅ **Guardrails are foundational**: Input → process → output validation

✅ **Humans stay involved**: HITL for high-risk decisions, approval workflows, audit trails

✅ **Transparency builds confidence**: Full message history, tool calls, reasoning chain

✅ **Monitor continuously**: Track performance, errors, and content safety violations

✅ **Build trust gradually**: Start conservative, increase autonomy as evidence builds
