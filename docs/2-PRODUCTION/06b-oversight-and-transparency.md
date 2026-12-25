# Chapter 2: Oversight & Transparency

## 🎯 Why Oversight Matters

Agents work best with human involvement at critical decision points. Oversight isn't about micromanagement—it's about maintaining control, building confidence, and catching errors.

> **Core Principle**: Humans stay in the loop for high-impact decisions. Agents handle routine tasks, humans handle exceptions.

---

## 🏗️ The Trust Framework: Oversight Dimensions

| Trust Dimension | Definition | Azure Tooling |
|---|---|---|
| **📖 Transparency Trust** | Explains reasoning, shows work | MAF Message History, Audit Logs, Tracing |
| **🎯 Value Alignment** | Optimizes for intended goals | Responsible AI, Impact Assessments, Human Feedback |

---

## 👁️ Human-In-The-Loop (HITL) Patterns

### Four Oversight Types

| Oversight Type | Timing | Use Case | Integration |
|---|---|---|---|
| **Pre-Execution** | Before agent runs | High-stakes decisions | Approval queue |
| **During Execution** | While agent is running | Long-running tasks | Session monitoring |
| **Post-Execution** | After agent completes | Error detection | Appeal/correction |
| **Continuous Audit** | Ongoing analysis | Compliance & fairness | Audit logs |

### Pre-Execution Approval

For high-risk operations, require human approval before the agent acts.

```python
from azure.servicebus import ServiceBusClient
from agent_framework import Agent

class ApprovalGate:
    """Route high-risk operations through human approval."""
    
    def __init__(self, maf_agent: Agent, service_bus_connection: str):
        self.agent = maf_agent
        self.service_bus = ServiceBusClient.from_connection_string(service_bus_connection)
        self.approval_queue = self.service_bus.get_queue_sender("agent-approvals")
    
    async def run_with_approval(self, goal: str, risk_level: str) -> dict:
        """Execute only after human approval for high-risk tasks."""
        
        if risk_level in ["high", "critical"]:
            # Send to approval queue
            approval_id = await self._request_approval(goal, risk_level)
            
            # Wait for human decision (timeout after 1 hour)
            approved = await self._wait_for_approval(approval_id, timeout=3600)
            
            if not approved:
                return {
                    "status": "rejected",
                    "reason": "Human reviewer did not approve",
                    "approval_id": approval_id
                }
        
        # Execute agent
        result = await self.agent.run(goal)
        
        # Audit log
        await self._audit_log(goal, result, risk_level)
        
        return {"status": "success", "result": result}
    
    async def _request_approval(self, goal: str, risk_level: str) -> str:
        """Send approval request to Service Bus queue."""
        import uuid
        approval_id = str(uuid.uuid4())
        
        message = {
            "approval_id": approval_id,
            "goal": goal,
            "risk_level": risk_level,
            "timestamp": datetime.now().isoformat()
        }
        
        await self.approval_queue.send_message(message)
        return approval_id
    
    async def _wait_for_approval(self, approval_id: str, timeout: int) -> bool:
        """Wait for human approval (poll approval service)."""
        # In production: integrate with approval backend
        # For now: placeholder
        return True  # Approval granted
    
    async def _audit_log(self, goal: str, result: str, risk_level: str):
        """Log to audit storage."""
        pass
```

### During-Execution Monitoring

For long-running tasks, let humans monitor and intervene.

```python
class MonitoredExecution:
    """Stream agent execution so humans can monitor and interrupt."""
    
    def __init__(self, maf_agent: Agent):
        self.agent = maf_agent
        self.session = None
        self.interrupt_flag = False
    
    async def run_with_monitoring(self, goal: str, human_monitor_callback):
        """Execute agent and stream execution to human."""
        
        # Start session (MAF persists state)
        result = await self.agent.run(goal)
        
        # Stream execution to human
        messages = await self.agent.get_messages()
        
        for msg in messages:
            # Show human each step
            should_continue = await human_monitor_callback(msg)
            
            if not should_continue:
                # Human interrupted execution
                return {
                    "status": "interrupted",
                    "reason": "Human stopped execution",
                    "last_message": msg.content
                }
        
        return {"status": "success", "result": result}
```

### Post-Execution Appeal

After agent completes, allow users to appeal/correct.

```python
class AppealableExecution:
    """Let users appeal or request correction of agent decisions."""
    
    def __init__(self, maf_agent: Agent, appeal_handler):
        self.agent = maf_agent
        self.appeal_handler = appeal_handler
    
    async def run_with_appeal(self, goal: str) -> dict:
        """Execute and allow user to appeal result."""
        
        result = await self.agent.run(goal)
        
        # Get full execution trace for appeal
        execution_trace = {
            "goal": goal,
            "result": result,
            "reasoning": await self.agent.get_messages(),
            "timestamp": datetime.now().isoformat()
        }
        
        return {
            "result": result,
            "trace": execution_trace,
            "appeal_handler": self.appeal_handler
        }
```

---

## 📢 Transparency and Explainability

Users trust agents more when they understand decisions. Transparency is non-negotiable.

### MAF's Built-in Transparency

MAF automatically preserves everything needed for explainability:

| Artifact | What It Shows | Use Case |
|----------|---------------|----------|
| **Message History** | Full conversation | Understand reasoning chain |
| **Tool Calls** | Every function executed | Show work, traceability |
| **Model Outputs** | Raw responses before filtering | Analyze decision quality |
| **Session State** | Context across turns | Multi-turn reasoning |

**Example: Extracting Reasoning Chain**:

```python
from agent_framework import Agent

class TransparentAgent:
    def __init__(self, maf_agent: Agent):
        self.agent = maf_agent
    
    async def run_and_explain(self, goal: str) -> dict:
        """Execute and extract full reasoning."""
        
        # Execute agent
        result = await self.agent.run(goal)
        
        # Get complete message history (MAF stores this automatically)
        messages = await self.agent.get_messages()
        
        # Extract reasoning chain
        reasoning_chain = []
        for msg in messages:
            if msg.role == "assistant":
                reasoning_chain.append({
                    "step": len(reasoning_chain) + 1,
                    "reasoning": msg.content,
                    "timestamp": msg.created_at
                })
        
        # Extract tool calls and results
        tool_calls = self._extract_tool_calls(messages)
        
        return {
            "answer": result,
            "reasoning_chain": reasoning_chain,
            "tools_used": tool_calls,
            "confidence": self._extract_confidence(messages)
        }
    
    def _extract_tool_calls(self, messages: list) -> list:
        """Show which tools were invoked and their results."""
        tools = []
        for msg in messages:
            if hasattr(msg, 'tool_calls'):
                for tool in msg.tool_calls:
                    tools.append({
                        "name": tool.function.name,
                        "arguments": tool.function.arguments,
                        "result": getattr(tool, 'result', 'pending')
                    })
        return tools
    
    def _extract_confidence(self, messages: list) -> str:
        """Infer confidence from reasoning quality."""
        # Count hedging language, alternatives considered, etc.
        confidence_signals = sum(
            1 for msg in messages
            if msg.role == "assistant"
            and any(word in msg.content.lower() 
                   for word in ["confident", "certain", "sure"])
        )
        
        if confidence_signals >= 3:
            return "High"
        elif confidence_signals >= 1:
            return "Medium"
        else:
            return "Low"
```

### Formatting for Humans

```python
class ExplainableResult:
    """Format agent results for human understanding."""
    
    def __init__(self, transparent_result: dict):
        self.transparent_result = transparent_result
    
    def render(self) -> str:
        """Render explanation in human-readable format."""
        
        output = []
        output.append("=" * 80)
        output.append("AGENT DECISION EXPLANATION")
        output.append("=" * 80)
        
        # Final answer
        output.append(f"\n📌 DECISION: {self.transparent_result['answer']}\n")
        
        # Confidence
        output.append(f"🎯 CONFIDENCE: {self.transparent_result['confidence']}\n")
        
        # Reasoning chain
        output.append("📋 REASONING CHAIN:")
        for step in self.transparent_result['reasoning_chain']:
            output.append(f"  Step {step['step']}: {step['reasoning']}\n")
        
        # Tools used
        output.append("\n🔧 TOOLS USED:")
        for tool in self.transparent_result['tools_used']:
            output.append(f"  • {tool['name']}({tool['arguments']})")
            output.append(f"    → Result: {tool['result']}\n")
        
        output.append("=" * 80)
        return "\n".join(output)
```

---

## 📊 Audit Trails

Complete audit trails enable compliance, debugging, and accountability.

### What to Audit

```python
class AuditLog:
    """Comprehensive audit trail for every agent execution."""
    
    def __init__(self, storage_client):
        self.storage = storage_client
    
    async def log_execution(self, execution_record: dict):
        """Log complete execution details."""
        
        audit_entry = {
            "timestamp": datetime.now().isoformat(),
            "user_id": execution_record.get("user_id"),
            "agent_name": execution_record.get("agent_name"),
            "goal": execution_record.get("goal"),
            "result": execution_record.get("result"),
            "status": execution_record.get("status"),
            "duration_ms": execution_record.get("duration_ms"),
            "tools_used": execution_record.get("tools_used"),
            "safety_checks": execution_record.get("safety_checks"),
            "human_approval": execution_record.get("human_approval"),
            "full_transcript": execution_record.get("full_transcript"),
        }
        
        # Store to Azure Blob Storage (immutable)
        await self.storage.upload_blob(
            container="audit-logs",
            name=f"{datetime.now().isoformat()}-{execution_record['execution_id']}.json",
            data=json.dumps(audit_entry)
        )
```

---

## 🔄 Continuous Improvement from Feedback

**Agents improve when users provide feedback.**

```python
class FeedbackLoop:
    """Collect user feedback and trigger improvements."""
    
    def __init__(self, maf_agent: Agent):
        self.agent = maf_agent
        self.feedback_log = []
    
    async def run_and_collect_feedback(self, goal: str) -> dict:
        """Execute agent and return feedback handler."""
        
        result = await self.agent.run(goal)
        execution_id = uuid.uuid4()
        
        return {
            "result": result,
            "execution_id": execution_id,
            "feedback_handler": self._create_feedback_handler(execution_id, goal, result)
        }
    
    def _create_feedback_handler(self, execution_id: str, goal: str, result: str):
        """Return callback for user feedback."""
        async def record_feedback(rating: int, comment: str = ""):
            self.feedback_log.append({
                "execution_id": execution_id,
                "goal": goal,
                "result": result,
                "rating": rating,  # 1-5 stars
                "comment": comment,
                "timestamp": datetime.now().isoformat()
            })
            
            # Trigger improvement if rating is low
            if rating < 3:
                await self._escalate_for_improvement(goal, result, comment)
        
        return record_feedback
    
    async def _escalate_for_improvement(self, goal: str, result: str, feedback: str):
        """Route low-quality results to improvement team."""
        # Log for model improvement analysis
        pass
```

---

## ✅ Oversight Checklist

Before deploying an agent, ensure:

- ☐ High-risk operations require approval
- ☐ Approval queue/workflow configured
- ☐ Message history preserved for auditing
- ☐ Audit logs written to immutable storage
- ☐ Transparency mechanisms exposed to users
- ☐ Appeal/correction process defined
- ☐ Feedback loop implemented
- ☐ Monitoring alerts for safety violations

---

## 🎓 Interview Prep: Oversight Questions

**Q: How do you involve humans in agent decisions?**
- Pre-execution: Approval workflows for high-risk operations
- During: Stream execution so humans can monitor and interrupt
- Post: Appeal/correction process and audit trails
- Continuous: Feedback loop for improvement

**Q: How can users understand why an agent made a decision?**
- Full message history preserved automatically
- Tool calls and results logged
- Reasoning chain extracted and formatted
- Confidence levels explicit

**Q: What if a user disagrees with the agent's decision?**
- Complete audit trail enables root cause analysis
- Appeal process for correction
- Feedback captured for improvement
- Human expert can review and override

---

## Key Takeaways

✅ **Humans stay in the loop**: Approval for high-risk, monitoring for long-running

✅ **MAF preserves everything**: Message history, tool calls, session state

✅ **Transparency builds trust**: Extract and explain reasoning chain

✅ **Audit trails enable compliance**: Log all executions, store immutably

✅ **Feedback drives improvement**: Collect ratings, escalate low quality

✅ **Errors are correctable**: Appeal process and human review

---

**Next**: [Chapter 3: Production Deployment](./06c-production-deployment.md) — Monitoring, security, and governance at scale.
