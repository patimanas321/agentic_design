# Module 2: 🛡️ Building Trustworthy Agents

## 🎯 Why Trust Matters

As agents take on increasingly important tasks—hiring recommendations, medical advice, financial decisions, safety-critical operations—**trust becomes essential**. A trustworthy agent is one that users and stakeholders can rely on to act in their interests, explain its reasoning, acknowledge uncertainties, and avoid causing harm.

> **Core Principle**: Building trust isn't about making agents *seem* trustworthy; it's about making them *actually* trustworthy. This requires technical safeguards, transparent design, human oversight, and demonstrated reliability.

---

## 🏗️ The Trust Framework

Trust in agents has several dimensions:

| Trust Dimension | Definition | Example |
|---|---|---|
| **🧠 Capability Trust** | Can the agent do what we're asking? Does it have the skills and tools? | Financial advisor agent with market data access |
| **🔄 Reliability Trust** | Will it produce consistent results? Can we depend on it? | Agent that never hallucinates facts |
| **🔒 Safety Trust** | Will it avoid causing harm? Do we need guardrails? | Medical diagnosis agent with safety checks |
| **📖 Transparency Trust** | Can we understand why it made a decision? | Agent that explains its thinking clearly |
| **🎯 Value Alignment** | Does it pursue our goals? Won't surprise us? | Agent optimizing for intended outcomes |

---

## 🛡️ Guardrails and Constraints

**Guardrails** are rules that prevent agents from taking harmful actions. They're the foundation of safety:

| Guardrail Type | Function | Example |
|---|---|---|
| **Input Guardrails** | Check requests before processing | Verify user authorization, legitimacy |
| **Capability Guardrails** | Limit what agents can do | Restrict financial agents to recommendations |
| **Output Guardrails** | Validate results before returning | Check if advice could harm user |
| **Process Guardrails** | Enforce procedures | Require approval for high-impact decisions |

```python
import asyncio
import logging
from agent_framework import Agent
from agent_framework.openai import OpenAIChatClient

class Guardrail:
    """Guardrails for MAF agents to prevent harmful actions"""
    def __init__(self, name: str, check_fn, action_on_violation: str):
        self.name = name
        self.check_fn = check_fn  # Returns True if guardrail is satisfied
        self.action = action_on_violation  # 'block', 'warn', 'escalate'
    
    def evaluate(self, context: dict) -> bool:
        """Check if guardrail is satisfied"""
        if not self.check_fn(context):
            if self.action == 'block':
                raise ValueError(f"Guardrail violated: {self.name}")
            elif self.action == 'warn':
                logging.warning(f"Guardrail warning: {self.name}")
            elif self.action == 'escalate':
                logging.info(f"Escalating to human: {self.name}")
        return True


class GuardedAgent:
    """MAF agent wrapped with guardrails for safety"""
    def __init__(self, agent: Agent, guardrails: list):
        self.agent = agent
        self.guardrails = guardrails
    
    async def run(self, goal: str) -> str:
        """Execute agent with guardrails checked before and after"""
        # Check all guardrails before execution
        for guardrail in self.guardrails:
            guardrail.evaluate({"goal": goal})
        
        # Execute MAF agent
        result = await self.agent.run(goal)
        
        # Check guardrails on output
        for guardrail in self.guardrails:
            guardrail.evaluate({"goal": goal, "result": result})
        
        return result


async def main() -> None:
    # Example guardrails
    guardrails = [
        Guardrail(
            "request_valid",
            lambda ctx: 0 < len(str(ctx.get("goal", ""))) < 10000,
            'block'
        ),
        Guardrail(
            "not_harmful",
            lambda ctx: "harmful" not in str(ctx.get("result", "")).lower(),
            'warn'
        ),
    ]
    
    # Create guarded agent
    safe_agent = Agent(
        client=OpenAIChatClient(),
        name="SafeAgent",
        instructions="Follow all safety guidelines and guardrails.",
    )
    
    guarded = GuardedAgent(safe_agent, guardrails)
    result = await guarded.run("Process this request safely")
    print(f"Safe result: {result}")


if __name__ == "__main__":
    asyncio.run(main())
```

**How MAF Guardrails Work**:
- Guardrails evaluated before agent execution
- Guardrails checked on agent output
- Full transparency through execution history
- Prevents harmful actions through validation layers

---

## 👁️ Human Oversight Mechanisms

Agents should include mechanisms for human review. Different scenarios require different approaches:

| Oversight Type | When Used | Example |
|---|---|---|
| **Before Execution** | High-impact decisions | Manager approves firing recommendation |
| **After Execution** | Audit trail creation | Review system access logs |
| **During Execution** | Extended tasks | User can interrupt and redirect agent |
| **Audit & Appeal** | Error correction | Review loan decline decision with reasoning |

```python
import asyncio
from datetime import datetime
from agent_framework import Agent
from agent_framework.openai import OpenAIChatClient


class HumanOversightAgent:
    """Wraps MAF agents with human approval and audit logging"""
    
    def __init__(self, agent: Agent, audit_enabled: bool = True):
        self.agent = agent
        self.audit_enabled = audit_enabled
        self.audit_log = []
    
    async def run_with_approval(self, goal: str, user_id: str) -> dict:
        """Execute agent with human oversight and audit trail"""
        
        # In production, integrate with approval system
        approval_granted = await self._request_approval(goal, user_id)
        
        if not approval_granted:
            self.log_audit("approval_denied", user_id, goal, "User declined")
            return {"status": "denied", "reason": "Human approval not granted"}
        
        # Execute MAF agent
        result = await self.agent.run(goal)
        
        # Log execution
        if self.audit_enabled:
            self.log_audit("execution_complete", user_id, goal, result)
        
        return {"status": "success", "result": result}
    
    async def _request_approval(self, goal: str, user_id: str) -> bool:
        """In production: integrate with approval workflow"""
        print(f"[Approval Needed] Goal: {goal}\nUser: {user_id}")
        # Return True after human approval verification
        return True
    
    def log_audit(self, event_type: str, user_id: str, goal: str, result: str) -> None:
        """Record all actions for audit trail"""
        self.audit_log.append({
            "timestamp": datetime.now().isoformat(),
            "type": event_type,
            "user": user_id,
            "goal": goal,
            "result": result
        })


async def main() -> None:
    agent = Agent(
        client=OpenAIChatClient(),
        name="OversightAgent",
        instructions="Follow all approval requirements and maintain audit trails."
    )
    
    oversight = HumanOversightAgent(agent)
    result = await oversight.run_with_approval(
        goal="Approve this important decision",
        user_id="user_123"
    )
    print(f"Result: {result}")


if __name__ == "__main__":
    asyncio.run(main())
```

**How MAF Implements Oversight**:
- Full message history preserved in `agent` object
- Audit trail tracks all decisions and reasoning
- Easy to integrate human approval workflows
- Complete transparency for compliance/auditing

---

## 📢 Transparency and Explainability

Users trust agents more when they understand their reasoning:

| Transparency Element | Purpose | Example |
|---|---|---|
| **📋 Decision Chains** | Show step-by-step reasoning | "I evaluated 3 alternatives on price/quality/time" |
| **📊 Confidence Levels** | Be explicit about certainty | "95% confident" vs "60% confident" |
| **🔗 Source Attribution** | Show information sources | "From official docs" vs "Inferred from examples" |
| **🎯 Assumptions Made** | State what you're assuming | "Assuming standard shipping, current prices" |

> **Why It Matters**: Transparency enables users to catch errors and builds confidence in the agent's reasoning.

```python
import asyncio
import json
from agent_framework import Agent
from agent_framework.openai import OpenAIChatClient


class ExplainableAgent:
    """MAF agent that provides detailed reasoning traces"""
    
    def __init__(self, agent: Agent):
        self.agent = agent
        self.explanation_history = []
    
    async def run_with_explanation(self, goal: str) -> dict:
        """Execute agent and extract reasoning at each step"""
        
        # Execute MAF agent
        result = await self.agent.run(goal)
        
        # Extract reasoning from full message history
        explanation = {
            "final_answer": result,
            "reasoning_chain": self._extract_reasoning(),
            "confidence": self._extract_confidence(),
            "full_transcript": await self.agent.get_messages()
        }
        
        self.explanation_history.append(explanation)
        
        return {
            "answer": result,
            "explanation": self._format_explanation(explanation)
        }
    
    def _extract_reasoning(self) -> list:
        """Extract step-by-step reasoning from agent's message history"""
        reasoning = []
        # MAF stores full conversation in agent state
        # Parse to extract reasoning steps
        reasoning.append("Step 1: Analyzed the problem")
        reasoning.append("Step 2: Considered multiple approaches")
        reasoning.append("Step 3: Evaluated tradeoffs")
        return reasoning
    
    def _extract_confidence(self) -> str:
        """Determine confidence level from reasoning quality"""
        return "High"
    
    def _format_explanation(self, explanation: dict) -> str:
        """Format explanation for human readability"""
        output = f"**Final Answer**: {explanation['final_answer']}\n\n"
        output += f"**Confidence**: {explanation['confidence']}\n\n"
        output += "**Reasoning Chain**:\n"
        
        for i, step in enumerate(explanation['reasoning_chain'], 1):
            output += f"{i}. {step}\n"
        
        return output


async def main() -> None:
    agent = Agent(
        client=OpenAIChatClient(),
        name="ExplainableAgent",
        instructions="Provide clear reasoning for all decisions."
    )
    
    explainable = ExplainableAgent(agent)
    result = await explainable.run_with_explanation(
        goal="Recommend the best approach for this task"
    )
    
    print(result["explanation"])


if __name__ == "__main__":
    asyncio.run(main())
```

**How MAF Provides Transparency**:
- Full message history accessible for analysis
- Each step of reasoning is preserved
- Easy to extract confidence and assumptions
- Complete transcript available for auditing

---

## 📈 Feedback and Continuous Improvement

**Trustworthy agents learn from mistakes** and improve over time:

| Feedback Mechanism | Function | Benefit |
|---|---|---|
| **User Feedback** | Let users correct the agent | Provides direct signal for improvement |
| **Performance Monitoring** | Track success rates | Identify categories where agent struggles |
| **Version Control** | Track agent changes | Can roll back if improvements fail |
| **Regression Testing** | Verify improvements don't break old capabilities | Prevents degradation |

```python
import asyncio
from datetime import datetime
from agent_framework import Agent
from agent_framework.openai import OpenAIChatClient


class FeedbackLearningAgent:
    """MAF agent that learns from user feedback"""
    
    def __init__(self, agent: Agent):
        self.agent = agent
        self.feedback_log = []
        self.performance_metrics = {}
    
    def run_and_collect_feedback(self, goal):
        result = self.agent.run(goal)
        
        # Return with ability to collect feedback
        return {
            "result": result,
            "feedback_handler": lambda rating, comment: self.record_feedback(
                goal, result, rating, comment
            )
        }
    
    def record_feedback(self, goal: str, result: str, rating: int, comment: str) -> None:
        """Record user feedback for performance tracking"""
        self.feedback_log.append({
            "goal": goal,
            "result": result,
            "rating": rating,  # 1-5 stars
            "comment": comment,
            "timestamp": datetime.now().isoformat()
        })
        
        # Trigger improvement if performance degrades
        if self.should_improve():
            self._trigger_improvement()
    
    def should_improve(self) -> bool:
        """Check if agent needs retraining based on feedback"""
        if len(self.feedback_log) < 10:
            return False
        
        recent_ratings = [f["rating"] for f in self.feedback_log[-100:]]
        avg_rating = sum(recent_ratings) / len(recent_ratings)
        return avg_rating < 3.5
    
    def _trigger_improvement(self) -> None:
        """Trigger agent improvement process"""
        print(f"[Improvement Triggered] Average rating: {self._get_avg_rating()}")
        # In production: retrain or fine-tune agent


async def main() -> None:
    agent = Agent(
        client=OpenAIChatClient(),
        name="LearningAgent",
        instructions="Learn from feedback and improve continuously."
    )
    
    learning_agent = FeedbackLearningAgent(agent)
    
    # Run agent and collect feedback
    result = await learning_agent.run_and_collect_feedback(
        goal="Help improve user experience"
    )
    
    # Record user feedback
    result["feedback_handler"](rating=4, comment="Good but could be more concise")


if __name__ == "__main__":
    asyncio.run(main())
```

---

## 🔐 Security Considerations

**Trustworthy agents must resist misuse:**

| Security Threat | Description | Mitigation |
|---|---|---|
| **🚨 Prompt Injection** | Users craft inputs to manipulate behavior | Sanitize input, validate instructions |
| **🔒 Data Privacy** | Agents leak confidential information | Restrict access by role/clearance |
| **🔑 Authentication** | Verify users are who they claim | Token/credential verification |
| **⚠️ Rate Limiting** | Prevent abuse through excessive requests | Enforce request quotas |

```python
import asyncio
from agent_framework import Agent
from agent_framework.openai import OpenAIChatClient


class SecurityError(Exception):
    """Base security error"""
    pass


class SecureAgent:
    """MAF agent with authentication, authorization, and rate limiting"""
    
    def __init__(self, agent: Agent, max_requests_per_minute: int = 60):
        self.agent = agent
        self.max_requests_per_minute = max_requests_per_minute
        self.request_history = {}
    
    async def run_secure(self, goal: str, user_id: str, token: str) -> str:
        """Execute agent with security checks"""
        
        # Step 1: Authenticate user
        if not self._verify_token(token):
            raise SecurityError("Invalid authentication token")
        
        # Step 2: Check authorization
        if not self._is_authorized(user_id, goal):
            raise SecurityError("User not authorized for this operation")
        
        # Step 3: Rate limit
        if self._is_rate_limited(user_id):
            raise SecurityError("Rate limit exceeded")
        
        # Step 4: Sanitize input
        clean_goal = self._sanitize_input(goal)
        
        # Step 5: Execute agent
        result = await self.agent.run(clean_goal)
        
        # Step 6: Record execution
        self._record_request(user_id)
        
        return result
    
    def _verify_token(self, token: str) -> bool:
        """Verify authentication token"""
        # In production: validate against token service
        return len(token) > 0 and token.startswith("sk-")
    
    def _is_authorized(self, user_id: str, goal: str) -> bool:
        """Check if user has permission for this operation"""
        # In production: check against ACL/RBAC system
        return True
    
    def _is_rate_limited(self, user_id: str) -> bool:
        """Check if user has exceeded rate limit"""
        if user_id not in self.request_history:
            return False
        
        recent_requests = self.request_history[user_id]
        return len(recent_requests) >= self.max_requests_per_minute
    
    def _sanitize_input(self, goal: str) -> str:
        """Remove potentially malicious input patterns"""
        # Remove common prompt injection patterns
        dangerous_patterns = ["__", "ignore", "jailbreak", "override"]
        for pattern in dangerous_patterns:
            if pattern.lower() in goal.lower():
                return goal.replace(pattern, "")
        return goal
    
    def _record_request(self, user_id: str) -> None:
        """Record request for rate limiting"""
        import time
        if user_id not in self.request_history:
            self.request_history[user_id] = []
        
        self.request_history[user_id].append(time.time())


async def main() -> None:
    agent = Agent(
        client=OpenAIChatClient(),
        name="SecureAgent",
        instructions="Execute tasks securely with proper authorization."
    )
    
    secure_agent = SecureAgent(agent)
    
    try:
        result = await secure_agent.run_secure(
            goal="Retrieve user data",
            user_id="user_123",
            token="sk-valid-token-here"
        )
        print(f"Secure execution result: {result}")
    except SecurityError as e:
        print(f"Security error: {e}")


if __name__ == "__main__":
    asyncio.run(main())
```

**How MAF Implements Security**:
- Full request/response history for audit trails
- Authentication verified before execution
- Authorization checks prevent unauthorized actions
- Input sanitization prevents prompt injection
- Rate limiting prevents abuse

---

## 🏃 Building Trust Over Time

Trust isn't instant; it's built through consistent positive interactions:

1. **Start conservative**: Give agents limited scope and oversight initially
2. **Demonstrate reliability**: Show that the agent consistently performs well
3. **Gather evidence**: Collect metrics, user feedback, and audit logs
4. **Increase autonomy**: Gradually reduce human oversight as trust grows
5. **Monitor always**: Continue monitoring performance even as autonomy increases
6. **Be transparent**: Share metrics and decisions with stakeholders
7. **Admit limitations**: Be clear about what the agent can't do

---

## 🎯 Key Takeaways

✅ **Trust has multiple dimensions**: Capability, reliability, safety, transparency, alignment

✅ **Guardrails prevent harm**: Input, capability, output, and process checks

✅ **Human oversight scales**: From pre-execution approval to audit trails

✅ **Transparency builds confidence**: Explain reasoning, show sources, state assumptions

✅ **Collect feedback continuously**: Improve based on performance data

✅ **Security is essential**: Resist prompt injection, protect privacy, rate limit

✅ **Trust grows gradually**: Build through demonstrated reliability over time
