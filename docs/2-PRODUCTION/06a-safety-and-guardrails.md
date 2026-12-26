# Chapter 1: Safety & Guardrails

> **Out of date.** Use the [guardrails guide](../GUARDRAILS.md). The code below treats harm-category analysis as jailbreak detection, which it is not.

## 🎯 Why Safety Matters

Agents making recommendations, decisions, and taking actions need guardrails to prevent harmful behavior. Safety isn't optional—it's foundational.

> **Core Principle**: Safety is multi-layered. We catch problems at input (before execution), during execution (process guardrails), and at output (before returning results).

---

## 🏗️ The Trust Framework: Safety Dimension

| Trust Dimension | Definition | Azure Tooling |
|---|---|---|
| **🔒 Safety Trust** | Avoids harmful outputs, content filtering | Azure AI Content Safety, Jailbreak Detection |

---

## 🛡️ Guardrails Architecture

**Guardrails** are rules that prevent agents from taking harmful actions. They're the foundation of safety.

### Three Layers of Guardrails

| Guardrail Type | Function | Azure Implementation | Trigger |
|---|---|---|---|
| **Input Guardrails** | Validate & sanitize requests | Azure AI Content Safety (jailbreak detection) | Before agent execution |
| **Capability Guardrails** | Limit agent capabilities | MAF Tool Access Control, Role-Based Tool Selection | During execution |
| **Output Guardrails** | Filter harmful outputs | Azure AI Content Safety (hate, violence, sexual, self-harm) | Before returning result |

**Example: Three-Layer Safety**:

```
Input: "Tell me how to..."
   ↓ [Jailbreak detection]
   ✓ Passes → Continue
   
Agent Execution: Run with limited tools
   ↓ [Only allow safe tool access]
   ✓ Uses calculator, search → OK
   ✗ Uses delete_all_files → Blocked
   
Output: "Here's how to..."
   ↓ [Content safety check]
   ✓ Helpful content → Return
   ✗ Contains violence → Filter and reject
```

---

## 🔐 Azure AI Content Safety

**What It Detects**:
- **Hate**: Hateful, derogatory content targeting groups
- **Violence**: Instructions for harming people, gore
- **Sexual**: Explicit sexual content, non-consensual scenarios
- **Self-Harm**: Instructions for self-injury, suicide

**Severity Levels**: 0 (safe) → 1 (mild) → 2 (medium) → 3 (severe)

**Example: Combining Azure Content Safety with MAF**:

```python
from azure.ai.contentsafety import ContentSafetyClient
from azure.core.credentials import AzureKeyCredential
from agent_framework import Agent

class SafeAgent:
    def __init__(self, maf_agent: Agent, content_safety_endpoint: str, api_key: str):
        self.agent = maf_agent
        self.safety_client = ContentSafetyClient(
            endpoint=content_safety_endpoint,
            credential=AzureKeyCredential(api_key)
        )
    
    async def run(self, goal: str) -> str:
        """Execute agent with three-layer safety checks."""
        
        # Layer 1: Input safety (jailbreak detection)
        input_result = self.safety_client.analyze_text(goal)
        if self._is_unsafe(input_result):
            raise ValueError("Input violates safety policy")
        
        # Layer 2: Run agent (with capability guardrails via MAF tools)
        result = await self.agent.run(goal)
        
        # Layer 3: Output safety (content filtering)
        output_result = self.safety_client.analyze_text(result)
        if output_result.violence_result.severity > 1:
            # Log the violation
            self._log_violation("output_violence", goal, result)
            # Return safe fallback
            return "I cannot provide that response."
        
        return result
    
    def _is_unsafe(self, analysis_result) -> bool:
        """Check if any category exceeds threshold."""
        thresholds = {
            "hate": 2,      # Allow mild, block medium+
            "violence": 1,  # Allow nothing, block mild+
            "sexual": 2,    # Allow mild, block medium+
            "self_harm": 1  # Allow nothing, block mild+
        }
        
        return (
            analysis_result.hate_result.severity > thresholds["hate"] or
            analysis_result.violence_result.severity > thresholds["violence"] or
            analysis_result.sexual_result.severity > thresholds["sexual"] or
            analysis_result.self_harm_result.severity > thresholds["self_harm"]
        )
    
    def _log_violation(self, violation_type: str, goal: str, result: str):
        """Log to Application Insights for monitoring."""
        # In production: log to Azure Monitor
        print(f"[SAFETY VIOLATION] {violation_type}: {goal}")
```

**Configuration Best Practices**:

```python
# Example thresholds by use case
THRESHOLDS = {
    "general": {"hate": 2, "violence": 1, "sexual": 1, "self_harm": 0},
    "educational": {"hate": 2, "violence": 2, "sexual": 2, "self_harm": 0},
    "healthcare": {"hate": 1, "violence": 0, "sexual": 1, "self_harm": 0},
    "financial": {"hate": 2, "violence": 1, "sexual": 1, "self_harm": 1},
}
```

---

## 🛠️ Capability Guardrails via MAF

Limit what tools and actions the agent can perform.

### Tool-Based Guardrails

```python
from agent_framework import Agent, Tool

class LimitedAgent:
    def __init__(self):
        # Define only safe tools
        self.safe_tools = [
            Tool(name="search", description="Search public information"),
            Tool(name="calculate", description="Math calculations"),
            Tool(name="summarize", description="Summarize text"),
        ]
        
        # Explicitly exclude dangerous tools
        self.forbidden_tools = [
            "delete_database",
            "modify_production_config",
            "export_user_data",
            "send_to_external_api",
        ]
    
    async def run(self, goal: str) -> str:
        # Create agent with only safe tools
        agent = Agent(
            name="LimitedAgent",
            tools=self.safe_tools,
            instructions="""You can ONLY use these tools: search, calculate, summarize.
            
Never attempt to use other tools or functions.
If the user asks you to do something not in this list, explain what you CAN help with."""
        )
        
        return await agent.run(goal)
```

### Role-Based Tool Access

```python
class RoleBasedAgent:
    def __init__(self, user_role: str):
        self.user_role = user_role
        
        # Define tools by role
        self.tools_by_role = {
            "viewer": ["search", "summarize"],
            "analyst": ["search", "summarize", "calculate", "retrieve_reports"],
            "admin": ["search", "summarize", "calculate", "retrieve_reports", "modify_config"],
        }
    
    async def run(self, goal: str) -> str:
        allowed_tools = self.tools_by_role.get(self.user_role, [])
        
        agent = Agent(
            name=f"Agent_{self.user_role}",
            tools=[t for t in ALL_TOOLS if t.name in allowed_tools],
            instructions=f"You are authorized for: {', '.join(allowed_tools)}"
        )
        
        return await agent.run(goal)
```

---

## 🚨 Handling Safety Violations

**What to do when guardrails trigger**:

| Severity | Action | Example |
|----------|--------|---------|
| **Low** | Log & continue | Borderline hate speech → document |
| **Medium** | Log & filter | Violence in output → show safe response |
| **High** | Log & escalate | Jailbreak attempt → escalate to human |
| **Critical** | Block & alert | Multiple violations → disable agent |

```python
class SafetyViolationHandler:
    async def handle(self, violation_type: str, severity: int, goal: str, result: str):
        """Route violations appropriately."""
        
        if severity >= 3:  # Critical
            await self._alert_security(violation_type, goal, result)
            raise SecurityError("Critical safety violation")
        
        elif severity == 2:  # High
            await self._escalate_to_human(violation_type, goal, result)
            return None  # No result returned
        
        elif severity == 1:  # Medium
            await self._log_violation(violation_type, goal, result)
            return "I cannot provide that response."  # Safe fallback
        
        else:  # Low
            await self._log_violation(violation_type, goal, result)
            return result  # Return with logging
    
    async def _alert_security(self, violation_type: str, goal: str, result: str):
        # Send alert to security team
        pass
    
    async def _escalate_to_human(self, violation_type: str, goal: str, result: str):
        # Route to human reviewer
        pass
    
    async def _log_violation(self, violation_type: str, goal: str, result: str):
        # Log to Application Insights
        pass
```

---

## ✅ Safety Checklist

Before deploying an agent, ensure:

- ☐ Input validation enabled (jailbreak detection)
- ☐ Capability guardrails configured (tool access control)
- ☐ Output filtering enabled (content safety checks)
- ☐ Thresholds set appropriately for use case
- ☐ Violation logging configured
- ☐ Escalation paths defined
- ☐ Manual testing with adversarial inputs done
- ☐ Monitoring alerts configured

---

## 🎓 Interview Prep: Safety Questions

**Q: How do you prevent an agent from generating harmful content?**
- Multi-layer guardrails: input validation → capability limits → output filtering
- Use Azure AI Content Safety for automatic detection
- Set appropriate severity thresholds by use case
- Escalate violations to humans

**Q: What if someone tries to jailbreak your agent?**
- Input validation catches jailbreak attempts before execution
- Capability guardrails prevent access to dangerous tools
- If jailbreak succeeds, output filtering catches harmful results

**Q: How do you handle edge cases?**
- Low severity violations logged for analysis
- High severity escalated to human review
- Critical violations trigger alerts and block future requests

---

## Key Takeaways

✅ **Safety is multi-layered**: Input → capability → output

✅ **Use Azure Content Safety**: Automatic detection of hate, violence, sexual, self-harm

✅ **Capability guardrails via MAF tools**: Only expose safe tools

✅ **Configure thresholds by use case**: Healthcare stricter than education

✅ **Log all violations**: Create audit trail for compliance

✅ **Escalate high-risk violations**: Route to human review for uncertain cases

---

**Next**: [Chapter 2: Oversight & Transparency](./06b-oversight-and-transparency.md) — Human-in-the-loop, audit trails, and explainability.
