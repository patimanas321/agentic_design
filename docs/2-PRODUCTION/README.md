# Module 2: Trustworthiness

**Build safe, reliable, and transparent AI agents with guardrails, oversight, and security.**

## 📚 What You'll Learn

Three critical dimensions of trust:

| Dimension | Focus | Topics |
|-----------|-------|--------|
| **🛡️ Safety** | Prevent harm | Content safety, guardrails, jailbreak detection |
| **👁️ Oversight** | Maintain control | Human-in-the-loop, transparency, audit trails |
| **🚀 Production** | Deploy reliably | Monitoring, security hardening, governance |

## 📖 Seven Chapters

| # | Chapter | Duration | Topics |
|---|---------|----------|--------|
| 1 | **[Safety & Guardrails](../GUARDRAILS.md)** | Short guide | Foundry guardrails, data protection, tool and action controls |
| 2 | **[Oversight & Transparency](./06b-oversight-and-transparency.md)** | 1 hour | Human approval, explainability, audit trails, feedback loops |
| 3 | **[Production Deployment](./06c-production-deployment.md)** | 1 hour | Monitoring, security hardening, governance, incident response |
| 4 | **[Security & Identity](./06d-security-and-identity.md)** | Short guide | Entra ID, Entra Agent ID, least privilege, acting on behalf of users |
| 5 | **[Evaluation](./06e-evaluation.md)** | Short guide | Test sets, scoring, pass marks, live scoring |
| 6 | **[Tracing & Monitoring](./06f-tracing-and-monitoring.md)** | Short guide | OpenTelemetry in Foundry, debugging a bad answer, alerts |
| 7 | **[Cost Estimation](./06g-cost-estimation.md)** | Short guide | Simple formula, worked example, ways to cut cost |

## 🎯 Learning Path

**After Module 1, follow this sequence**:

1. Start with [Safety & Guardrails](../GUARDRAILS.md)
   - Multi-layer safety architecture
   - Azure Content Safety integration
   - Handling violations

2. Then [Oversight & Transparency](./06b-oversight-and-transparency.md)
   - Human-in-the-loop patterns
   - Explaining agent decisions
   - Building audit trails

3. Then [Production Deployment](./06c-production-deployment.md)
   - Monitoring with Application Insights
   - Security best practices
   - Governance and incident response

4. Then [Security & Identity](./06d-security-and-identity.md)
   - Entra ID for users, Entra Agent ID for agents
   - Least privilege with no stored keys
   - Acting on behalf of the user

5. Then [Evaluation](./06e-evaluation.md)
   - Prove it works before and after every change

6. Then [Tracing & Monitoring](./06f-tracing-and-monitoring.md)
   - See what happened in one request and in all of them

7. Finally [Cost Estimation](./06g-cost-estimation.md)
   - Know what drives the monthly bill

**Time**: 2.5-3 hours | **Difficulty**: Intermediate

## 🔑 Key Concepts

✅ **Safety**: Multi-layer guardrails (input → process → output)
✅ **Azure Content Safety**: Automatic detection of harmful content
✅ **HITL Patterns**: Pre-execution, during, post-execution, continuous audit
✅ **Transparency**: Extract reasoning chains from MAF message history
✅ **Audit Trails**: Complete execution records for compliance
✅ **Monitoring**: Application Insights for production visibility
✅ **Security**: Azure AD, Key Vault, rate limiting
✅ **Governance**: Version management, gradual rollout, incident response

## 🎓 Interview Prep

**Chapter 1 (Safety)**:
- "How do you prevent harmful outputs?" → Guardrails + Content Safety
- "What if someone tries to jailbreak the agent?" → Input validation + capability limits
- "How do you handle edge cases?" → Severity-based escalation

**Chapter 2 (Oversight)**:
- "How do you involve humans in decisions?" → Approval workflows, monitoring, appeal
- "Can users understand why the agent decided X?" → Message history, reasoning chain
- "What happens if the agent makes a mistake?" → Audit trail, correction process

**Chapter 3 (Production)**:
- "How do you monitor agents at scale?" → Application Insights + dashboards
- "What's your incident response plan?" → Detection → response → recovery
- "How do you keep secrets secure?" → Key Vault + Azure AD
- "What's your deployment process?" → Canary → staged → production

**Chapter 4 (Security & Identity)**:
- "How does an agent prove who it is?" → Entra Agent ID, created by Foundry
- "How do you stop one user seeing another's data?" → Act on behalf of the signed-in user

**Chapters 5-7 (Evaluation, Tracing, Cost)**:
- "How do you know your agent is good?" → Test set, scores per part, pass marks
- "A user got a bad answer. How do you debug it?" → Open the trace: search, tool or model?
- "What does it cost per month?" → Per request × volume + fixed services

## 💡 After This Module

You'll be able to:
- Design safety mechanisms with Azure AI Content Safety
- Implement human-in-the-loop oversight patterns
- Extract and explain agent reasoning chains
- Build comprehensive audit trails
- Monitor production agents with Application Insights
- Harden security with Azure AD & Key Vault
- Handle incidents and recover gracefully
- Answer any trustworthiness question in interviews

---

**Next Step**: Continue to [Module 3: Multi-Agent Systems](../3-COORDINATION/README.md) for orchestration patterns
