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

---```python
from autogen import AssistantAgent, UserProxyAgent, register_function_for_executor

class Guardrail:
    """Guardrails for MAF agents to prevent harmful actions"""
    def __init__(self, name, check_fn, action_on_violation):
        self.name = name
        self.check_fn = check_fn  # Returns True if guardrail is satisfied
        self.action = action_on_violation  # 'block', 'warn', 'escalate'
    
    def evaluate(self, context):
        """Check if guardrail is satisfied"""
        if not self.check_fn(context):
            if self.action == 'block':
                raise GuardrailViolation(f"Guardrail violated: {self.name}")
            elif self.action == 'warn':
                logging.warning(f"Guardrail warning: {self.name}")
            elif self.action == 'escalate':
                return escalate_to_human(context, reason=self.name)
        return True

class GuardedAgent:
    """MAF agent wrapped with guardrails for safety"""
    def __init__(self, agent, guardrails):
        self.agent = agent  # AssistantAgent or UserProxyAgent
        self.guardrails = guardrails
    
    def run(self, goal):
        # Check all guardrails before execution
        for guardrail in self.guardrails:
            guardrail.evaluate({"goal": goal})
        
        # Execute MAF agent
        user = UserProxyAgent(name="user", human_input_mode="NEVER")
        user.initiate_chat(self.agent, message=goal)
        result = self.agent.chat_messages[-1].get("content") if self.agent.chat_messages else None
        
        # Check guardrails on output
        for guardrail in self.guardrails:
            guardrail.evaluate({"goal": goal, "result": result})
        
        return result

# Example guardrails
guardrails = [
    Guardrail("user_authorized", 
              lambda ctx: check_user_permission(ctx.get("user", "")), 
              'block'),
    Guardrail("request_valid",
              lambda ctx: 0 < len(str(ctx.get("goal", ""))) < 10000,
              'block'),
    Guardrail("not_medical_advice",
              lambda ctx: not contains_medical_decision(str(ctx.get("result", ""))),
              'warn'),
]

# Create guarded agent
safe_agent = AssistantAgent(
    name="SafeAgent",
    llm_config={"model": "gpt-4"},
    system_message="Follow all safety guidelines and guardrails."
)

guarded = GuardedAgent(safe_agent, guardrails)
result = guarded.run("Process this request")
```

**How MAF Guardrails Work**:
- Guardrails evaluated before agent execution
- Guardrails checked on agent output
- `chat_messages` provides transparency for auditing

## 👁️ Human Oversight Mechanisms

Agents should include mechanisms for human review. Different scenarios require different approaches:

| Oversight Type | When Used | Example |
|---|---|---|
| **Before Execution** | High-impact decisions | Manager approves firing recommendation |
| **After Execution** | Audit trail creation | Review system access logs |
| **During Execution** | Extended tasks | User can interrupt and redirect agent |
| **Audit & Appeal** | Error correction | Review loan decline decision with reasoning |

---```python
class HumanOversightAgent:
    def __init__(self, agent, approval_required_for=None, audit_enabled=True):
        self.agent = agent
        self.approval_required = approval_required_for or []
        self.audit_enabled = audit_enabled
        self.audit_log = []
    
    def run(self, goal, user_id):
        # Determine if approval is needed
        if self.needs_approval(goal):
            # Get human approval
            approval = request_human_approval(goal, user_id)
            if not approval["approved"]:
                self.log_audit("approval_denied", user_id, goal, approval["reason"])
                return f"Request denied: {approval['reason']}"
        
        # Execute MAF agent with human oversight
        user = UserProxyAgent(name="user", human_input_mode="NEVER")
        user.initiate_chat(self.agent, message=goal)
        result = self.agent.chat_messages[-1].get("content") if self.agent.chat_messages else None
        
        # Audit log
        if self.audit_enabled:
            self.log_audit("execution", user_id, goal, result)
        
        return result
    
    def needs_approval(self, goal):
        for trigger in self.approval_required:
            if trigger.matches(goal):
                return True
        return False
    
    def log_audit(self, event_type, user_id, goal, result):
        self.audit_log.append({
            "timestamp": datetime.now(),
            "type": event_type,
            "user": user_id,
            "goal": goal,
            "result": result
        })
```

## 📢 Transparency and Explainability

Users trust agents more when they understand their reasoning:

| Transparency Element | Purpose | Example |
|---|---|---|
| **📋 Decision Chains** | Show step-by-step reasoning | "I evaluated 3 alternatives on price/quality/time" |
| **📊 Confidence Levels** | Be explicit about certainty | "95% confident" vs "60% confident" |
| **🔗 Source Attribution** | Show information sources | "From official docs" vs "Inferred from examples" |
| **🎯 Assumptions Made** | State what you're assuming | "Assuming standard shipping, current prices" |

> **Why It Matters**: Transparency enables users to catch errors and builds confidence in the agent's reasoning.

---```python
from autogen import AssistantAgent, UserProxyAgent

class ExplainableAgent:
    """MAF agent with detailed explanations and reasoning traces"""
    def __init__(self, agent):
        self.agent = agent  # AssistantAgent or ConversableAgent
        self.explanation_history = []
    
    def run_with_explanation(self, goal):
        # Execute MAF agent - full conversation is preserved
        user = UserProxyAgent(name="user", human_input_mode="NEVER")
        user.initiate_chat(self.agent, message=goal)
        
        # MAF's chat_messages contains the full reasoning trace
        result = self.agent.chat_messages[-1].get("content") if self.agent.chat_messages else None
        
        # Build explanation from chat history
        explanation = {
            "final_answer": result,
            "reasoning_chain": self._extract_reasoning(self.agent.chat_messages),
            "confidence": self._extract_confidence(self.agent.chat_messages),
            "sources": self._extract_sources(self.agent.chat_messages),
            "assumptions": self._extract_assumptions(self.agent.chat_messages),
            "full_transcript": self.agent.chat_messages
        }
        
        self.explanation_history.append(explanation)
        
        return {
            "answer": result,
            "explanation": self._format_explanation(explanation)
        }
    
    def _extract_reasoning(self, messages):
        """Extract step-by-step reasoning from MAF chat history"""
        reasoning = []
        for msg in messages:
            if msg.get("role") == "assistant":
                reasoning.append(msg.get("content", ""))
        return reasoning
    
    def _extract_confidence(self, messages):
        """Extract confidence level if mentioned in messages"""
        for msg in messages:
            if "confident" in msg.get("content", "").lower():
                return "High"
        return "Medium"
    
    def _extract_sources(self, messages):
        """Extract sources mentioned in reasoning"""
        return []  # Custom logic to parse sources from messages
    
    def _extract_assumptions(self, messages):
        """Extract assumptions made during reasoning"""
        return []  # Custom logic to parse assumptions from messages
    
    def _format_explanation(self, explanation):
        output = f"Answer: {explanation['final_answer']}\n\n"
        output += f"Confidence: {explanation['confidence']}\n\n"
        output += "Reasoning:\n"
        for i, step in enumerate(explanation['reasoning_chain']):
            output += f"{i+1}. {step}\n"
        
        if explanation['sources']:
            output += f"\nSources: {', '.join(explanation['sources'])}\n"
        
        if explanation['assumptions']:
            output += f"\nAssumptions: {', '.join(explanation['assumptions'])}\n"
        
        return output
```

**How MAF Provides Transparency**:
- `chat_messages` contains full reasoning trace
- Each message preserves agent's thinking process
- Easy to extract confidence, sources, assumptions
- Full transcript available for auditing

## 📈 Feedback and Continuous Improvement

**Trustworthy agents learn from mistakes** and improve over time:

| Feedback Mechanism | Function | Benefit |
|---|---|---|
| **User Feedback** | Let users correct the agent | Provides direct signal for improvement |
| **Performance Monitoring** | Track success rates | Identify categories where agent struggles |
| **Version Control** | Track agent changes | Can roll back if improvements fail |
| **Regression Testing** | Verify improvements don't break old capabilities | Prevents degradation |

---```python
class LearningAgent:
    def __init__(self, base_agent):
        self.agent = base_agent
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
    
    def record_feedback(self, goal, result, rating, comment):
        self.feedback_log.append({
            "goal": goal,
            "result": result,
            "rating": rating,  # 1-5 stars or thumbs up/down
            "comment": comment,
            "timestamp": datetime.now()
        })
        
        # Trigger retraining if necessary
        if self.should_retrain():
            self.agent.improve_from_feedback(self.feedback_log)
    
    def should_retrain(self):
        # Retrain if performance degrades below threshold
        avg_rating = sum(f["rating"] for f in self.feedback_log[-100:]) / 100
        return avg_rating < 3.5
```

## 🔐 Security Considerations

**Trustworthy agents must resist misuse:**

| Security Threat | Description | Mitigation |
|---|---|---|
| **🚨 Prompt Injection** | Users craft inputs to manipulate behavior | Build resilience to instruction override |
| **🔒 Data Privacy** | Agents leak confidential information | Restrict access by role/clearance |
| **🔑 Authentication** | Verify users are who they claim | Token/credential verification |
| **⚠️ Rate Limiting** | Prevent abuse through excessive requests | Enforce request quotas |

---```python
class SecureAgent:
    def __init__(self, agent, security_config):
        self.agent = agent
        self.security = security_config
        self.request_counts = {}
    
    def run(self, goal, user_id, auth_token):
        # Authenticate
        if not self.security.verify_token(auth_token):
            raise AuthenticationError("Invalid token")
        
        # Check authorization
        if not self.security.is_authorized(user_id, goal):
            raise AuthorizationError("User not authorized for this action")
        
        # Rate limiting
        if self.is_rate_limited(user_id):
            raise RateLimitError("Too many requests")
        
        self.request_counts[user_id] = self.request_counts.get(user_id, 0) + 1
        
        # Sanitize input
        clean_goal = self.security.sanitize_input(goal)
        
        # Execute
        return self.agent.run(clean_goal)
    
    def is_rate_limited(self, user_id):
        count = self.request_counts.get(user_id, 0)
        return count > self.security.requests_per_minute
```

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
