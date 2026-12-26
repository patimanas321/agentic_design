# Chapter 3: Production Deployment

## 🎯 Why Deployment Governance Matters

Shipping an agent isn't the end—it's the beginning. Production agents need monitoring, security hardening, and governance to maintain trust.

> **Core Principle**: What you can't measure, you can't manage. Comprehensive observability is non-negotiable in production.

---

## 🏗️ The Trust Framework: Production Dimensions

| Trust Dimension | Definition | Azure Tooling |
|---|---|---|
| **🔄 Reliability Trust** | Consistent results, error handling, recovery | Azure Monitor, Application Insights, Circuit Breakers |
| **🧠 Capability Trust** | Correct skills/tools, proper functioning | MAF Skills, Tool Definitions, Function Calling |

---

## 📊 Monitoring and Observability

### Key Metrics to Track

| Metric | Purpose | Threshold | Action |
|--------|---------|-----------|--------|
| **Latency** | How fast is the agent? | P95 < 10s | Alert if > 15s |
| **Error Rate** | How often does it fail? | < 1% | Alert if > 2% |
| **Safety Violations** | Guardrails triggered? | 0 expected | Alert on any |
| **Tool Success Rate** | Do tools work reliably? | > 99% | Investigate < 98% |
| **User Satisfaction** | Feedback rating | > 4.0 / 5.0 | Escalate < 3.5 |

### Azure Application Insights Integration

> **Use [Tracing and Monitoring](./06f-tracing-and-monitoring.md) instead of the code below.** MAF and Foundry now create these traces for you, and `AzureMonitorTracer` does not exist in the current Azure package.

**Real-time monitoring with OpenTelemetry**:

```python
from azure.monitor.opentelemetry import AzureMonitorTracer
from agent_framework import Agent
from datetime import datetime

class MonitoredAgent:
    def __init__(self, maf_agent: Agent, tracer: AzureMonitorTracer):
        self.agent = maf_agent
        self.tracer = tracer
    
    async def run_with_monitoring(self, goal: str, user_id: str) -> dict:
        """Execute agent with comprehensive monitoring."""
        
        with self.tracer.start_as_current_span("agent_execution") as span:
            start_time = datetime.now()
            
            # Span attributes for filtering in Application Insights
            span.set_attribute("goal", goal)
            span.set_attribute("user_id", user_id)
            span.set_attribute("agent_name", self.agent.name)
            
            try:
                # Execute agent
                result = await self.agent.run(goal)
                
                # Record success metrics
                duration_ms = (datetime.now() - start_time).total_seconds() * 1000
                span.set_attribute("success", True)
                span.set_attribute("duration_ms", duration_ms)
                span.set_attribute("result_length", len(str(result)))
                
                return {
                    "status": "success",
                    "result": result,
                    "metrics": {
                        "duration_ms": duration_ms,
                        "success": True
                    }
                }
            
            except Exception as e:
                # Record error metrics
                span.set_attribute("error", str(e))
                span.set_attribute("success", False)
                span.set_attribute("error_type", type(e).__name__)
                
                # Re-raise for handling upstream
                raise
```

### Alerting Rules

```yaml
# Example: Azure Monitor Alert Rules

alerts:
  - name: "Agent Latency High"
    metric: "agent_execution_duration_ms"
    condition: "P95 > 15000"
    frequency: "5m"
    severity: "warning"
  
  - name: "Agent Error Rate Spike"
    metric: "agent_execution_success"
    condition: "failure_rate > 0.02"
    frequency: "5m"
    severity: "critical"
  
  - name: "Safety Violation Detected"
    metric: "safety_guardrail_violations"
    condition: "count > 0"
    frequency: "1m"
    severity: "critical"
  
  - name: "User Satisfaction Drop"
    metric: "feedback_rating_average"
    condition: "avg < 3.5"
    frequency: "1h"
    severity: "warning"
```

---

## 🔐 Security Hardening

### Authentication & Authorization

**Use Azure AD (Entra ID) for all authentication**:

```python
from azure.identity import DefaultAzureCredential
from azure.keyvault.secrets import SecretClient
from agent_framework import Agent

class SecureAgent:
    def __init__(self):
        # Use managed identity (no hardcoded credentials)
        credentials = DefaultAzureCredential()
        
        # Get API keys from Key Vault (never in code)
        vault_url = "https://your-vault.vault.azure.net/"
        secret_client = SecretClient(vault_url, credentials)
        self.openai_key = secret_client.get_secret("openai-api-key").value
    
    async def run_secure(self, goal: str, user_identity) -> str:
        """Execute agent with authentication & authorization."""
        
        # 1. Verify Azure AD token
        if not await self._verify_token(user_identity):
            raise PermissionError("Invalid or expired token")
        
        # 2. Check RBAC authorization
        if not await self._check_authorization(user_identity, goal):
            raise PermissionError("User not authorized for this operation")
        
        # 3. Rate limit by user
        if await self._is_rate_limited(user_identity):
            raise RateLimitError("Too many requests")
        
        # 4. Execute agent (secrets already loaded securely)
        result = await self.agent.run(goal)
        
        return result
    
    async def _verify_token(self, identity) -> bool:
        """Verify Azure AD token is valid."""
        # Token already verified by Azure auth middleware
        return identity.is_authenticated
    
    async def _check_authorization(self, identity, goal: str) -> bool:
        """Check RBAC permissions."""
        required_role = self._get_required_role(goal)
        user_roles = identity.roles
        return required_role in user_roles
    
    async def _is_rate_limited(self, identity) -> bool:
        """Check rate limit by user."""
        # In production: use Azure Cache for Redis
        pass
    
    def _get_required_role(self, goal: str) -> str:
        """Determine what role is needed for this operation."""
        if any(word in goal.lower() for word in ["delete", "modify", "admin"]):
            return "agent_admin"
        elif any(word in goal.lower() for word in ["create", "update"]):
            return "agent_analyst"
        else:
            return "agent_viewer"
```

### Secrets Management

**Always use Azure Key Vault**:

```python
# ✅ CORRECT: Keys in Key Vault
from azure.keyvault.secrets import SecretClient
secret_client = SecretClient(vault_url, credentials)
openai_key = secret_client.get_secret("openai-key").value

# ❌ WRONG: Keys in code
openai_key = "sk-proj-abc123..."  # Never do this!

# ❌ WRONG: Keys in .env files
load_dotenv()
openai_key = os.getenv("OPENAI_API_KEY")  # Only for local dev
```

---

## 🛡️ Security Best Practices

| Threat | Prevention | Implementation |
|--------|-----------|-----------------|
| **Prompt Injection** | Input validation | Azure Content Safety + guardrails |
| **Data Leakage** | Access control | RBAC via Azure AD |
| **Credential Exposure** | Secret management | Azure Key Vault |
| **API Key Abuse** | Rate limiting | Redis-backed counters |
| **Unauthorized Access** | Authentication | Azure AD token verification |

---

## 🏗️ Deployment Checklist

Before moving to production:

### Code Quality
- ☐ All secrets in Key Vault (not in code)
- ☐ Error handling for all external calls
- ☐ Input validation and sanitization
- ☐ Timeout handling (no hanging requests)
- ☐ Logging at appropriate levels

### Safety
- ☐ Azure Content Safety enabled
- ☐ Guardrails configured and tested
- ☐ Adversarial input testing passed
- ☐ Output filtering working correctly
- ☐ Safety violations alert configured

### Oversight
- ☐ Approval workflows configured
- ☐ Audit logging enabled
- ☐ Message history preserved
- ☐ Appeal process documented
- ☐ Transparency mechanisms exposed

### Monitoring
- ☐ Application Insights configured
- ☐ Key metrics dashboard created
- ☐ Alert rules set up
- ☐ On-call rotation established
- ☐ Runbooks for common issues written

### Security
- ☐ Azure AD authentication enabled
- ☐ RBAC roles configured
- ☐ Rate limiting enabled
- ☐ DDoS protection configured
- ☐ WAF (Web Application Firewall) rules set

### Documentation
- ☐ Agent capabilities documented
- ☐ Limitations clearly stated
- ☐ Known issues tracked
- ☐ Escalation paths documented
- ☐ Runbooks written for ops team

---

## 📈 Production Governance

### Responsible AI Review

Before production, have team review:

**Fairness**:
- Does the agent treat all users equally?
- Are there demographic biases in results?
- Test with diverse inputs

**Transparency**:
- Can users understand reasoning?
- Is confidence level clear?
- Can decisions be explained?

**Accountability**:
- Who is responsible if it fails?
- What's the escalation path?
- Is there an appeal process?

**Safety**:
- What harms could it cause?
- What guardrails are in place?
- How is harm detected?

### Version Management

```python
class AgentVersioning:
    """Track agent versions and enable rollback."""
    
    async def deploy(self, agent_config: dict, version: str):
        """Deploy agent version."""
        # Store config in Azure Blob Storage
        # Tag with version
        # Update routing rules
        pass
    
    async def rollback(self, previous_version: str):
        """Rollback to previous version if issues detected."""
        # Retrieve config from storage
        # Route traffic back to previous version
        # Notify stakeholders
        pass
    
    async def get_deployment_history(self):
        """Get list of all deployments."""
        # Return version timeline
        pass
```

### Gradual Rollout

```python
# Start with canary: 5% of traffic
# Monitor for 24 hours
# Expand to 50% if no issues
# Full rollout if healthy

deployment_stages = {
    "canary": {"traffic_percent": 5, "duration_hours": 24},
    "staged": {"traffic_percent": 50, "duration_hours": 24},
    "production": {"traffic_percent": 100, "duration_hours": None},
}
```

---

## 🚨 Incident Response

### Detection

Automated alerts should trigger for:
- Multiple safety violations
- Error rate spike
- Latency degradation
- Unusual user patterns

### Response

```python
class IncidentResponse:
    """Handle agent incidents."""
    
    async def handle_incident(self, alert_name: str, severity: str):
        """Route incident appropriately."""
        
        if severity == "critical":
            # Immediately disable agent
            await self._disable_agent()
            # Page on-call engineer
            await self._page_oncall()
        
        elif severity == "high":
            # Throttle to 50% traffic
            await self._throttle_traffic(0.5)
            # Create incident ticket
            await self._create_incident()
        
        else:  # medium/low
            # Log and monitor
            await self._log_incident()
```

### Recovery

After incident, implement:
- Root cause analysis (RCA)
- Preventive measures
- Improved monitoring
- Updated runbooks
- Team retrospective

---

## ✅ Post-Deployment Monitoring

### First Week
- Monitor all metrics closely
- Watch for unexpected behavior
- Collect user feedback
- Document any issues

### First Month
- Analyze patterns from first week
- Optimize thresholds
- Tune alert rules
- Assess business impact

### Ongoing
- Monthly performance reviews
- Quarterly security assessments
- Continuous improvement from feedback
- Version updates as needed

---

## 🎓 Interview Prep: Production Questions

**Q: How do you monitor agents in production?**
- Application Insights for latency/errors/safety
- Custom dashboards for key metrics
- Alert rules for anomalies
- Regular reviews and optimization

**Q: What happens if an agent starts failing?**
- Automated alerts trigger immediately
- Error rate monitored continuously
- Gradual rollout strategy limits blast radius
- Rollback mechanism for quick recovery

**Q: How do you secure an agent system?**
- Azure AD for authentication
- RBAC for authorization
- Key Vault for secrets (never in code)
- Rate limiting and input validation

**Q: What's your deployment process?**
- Code → Staging (full governance)
- Canary → 5% traffic, 24h monitoring
- Staged → 50% traffic, 24h monitoring
- Production → Full rollout with continued monitoring

---

## Key Takeaways

✅ **Monitor everything**: Latency, errors, safety, satisfaction

✅ **Use Application Insights**: Real-time visibility into production

✅ **Secure with Azure AD & Key Vault**: Never hardcode credentials

✅ **Gradual rollout**: Canary → staged → full

✅ **Have incident response plan**: Detection, response, recovery

✅ **Governance matters**: Approval workflows, audit trails, accountability

✅ **Continuous improvement**: Monitor, learn, optimize

---

**Back to**: [Module 2 Overview](./README.md) — Complete trustworthiness framework.
