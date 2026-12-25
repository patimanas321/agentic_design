# Module 1.8: Skills - Reusable Behavioral Guidance

## What Are Skills?

**Skills** are reusable packages of behavioral guidance—instructions, reference material, and optional scripts—that agents can load and use to handle specific domains or tasks.

Instead of hardcoding the same instructions into every agent, you package them once as a skill and reference it multiple times.

### Skills vs. Tools

| Aspect | Skills | Tools |
|--------|--------|-------|
| **Purpose** | HOW agents should behave/think | WHAT agents can do (actions) |
| **Example** | "Always cite sources for financial advice" | "Query a database" |
| **Storage** | Markdown instructions (SKILL.md) | APIs, MCP servers |
| **When Used** | Agent loads when task matches skill domain | Agent calls when it needs to act |

---

## When and Why Use Skills?

### When to Use Skills

Add skills to your agent when:
- You have **cluster of related knowledge** (instructions + reference docs) that belongs together
- **Multiple agents** need the same guidance and you want a single source of truth
- You want to **manage context efficiently**—agents only load skill details when relevant

### Why Use Skills

**Problem (without skills):**
```
Agent 1 instructions: "Escalate refunds over $500 to manager. Follow GDPR..."
Agent 2 instructions: "Escalate refunds over $500 to manager. Follow GDPR..."
Agent 3 instructions: "Escalate refunds over $500 to manager. Follow GDPR..."
...
Agent 50 instructions: Same rules duplicated
↓
Maintenance nightmare: Change GDPR rule? Update 50 agents.
```

**Solution (with skills):**
```
Create once: escalation-policy skill (versioned, centralized)
Agent 1: Reference escalation-policy v2.1.0
Agent 2: Reference escalation-policy v2.1.0
Agent 50: Reference escalation-policy v2.1.0
↓
Update rule? Change skill version. All agents get new behavior.
```

---

## Skill Structure

Every skill is a folder containing:

```
escalation-policy/
├── SKILL.md              # Required: metadata + instructions
├── references/           # Optional: policy docs, FAQs
│   └── gdpr-checklist.md
├── scripts/              # Optional: executable code
│   └── validate.py
└── assets/              # Optional: templates
    └── template.md
```

### SKILL.md Format

```markdown
---
name: escalation-policy
description: When and how to escalate customer support tickets. Use when handling refunds, legal issues, or customer complaints.
license: proprietary
metadata:
  author: support-team
  version: "2.1"
---

# Escalation Policy

## When to Escalate
- Refund request > $500
- Customer mentions GDPR/legal
- Escalate within 1 hour

[Rest of instructions...]
```

**Required fields:**
- `name`: Lowercase, numbers, hyphens only. Max 64 chars.
- `description`: What it does, when to use it. Max 1024 chars.

---

## Two Options: MAF vs. Azure AI Foundry

Both platforms support skills, but they handle them differently.

### Option 1: Microsoft Agent Framework (MAF)

**How it works:**
- Skills stored in your **local filesystem** (or Git repo)
- Agent discovers skills from directories you specify
- Skills are **tied to your project**—not shared across projects

**Example:**
```python
from agent_framework import create_harness_agent
from pathlib import Path

agent = create_harness_agent(
    client=client,
    skills_paths=Path("./skills"),  # Agent loads skills from local folder
)
```

**When to use:**
- Building local/on-premise agents
- Skills are project-specific
- Rapid iteration and local development

---

### Option 2: Azure AI Foundry

**How it works:**
- Skills stored in **Foundry platform** (cloud)
- Agent references skills by name + version
- Skills are **shareable across projects and teams**
- Foundry tracks versions, updates, audit trail

**Example:**
```python
from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import SkillReference

client = AIProjectClient.from_connection_string(...)

agent = client.agents.create(
    model="gpt-4",
    instructions="You are a support agent.",
    skills=[
        SkillReference(name="escalation-policy", version="2.1.0"),
        SkillReference(name="gdpr-compliance", version="1.0.0"),
    ]
)
```

**When to use:**
- Building hosted agents in Foundry
- Skills need to be **shared across multiple teams/projects**
- Enterprise governance required

---

## Key Difference: Sharing

| Aspect | MAF | Foundry |
|--------|-----|---------|
| **Storage** | Filesystem (local/Git) | Cloud platform |
| **Sharing** | ❌ Local to project | ✅ Shareable across projects |
| **Versioning** | Manual (Git) | Built-in (Foundry tracks versions) |
| **Best for** | Local development | Enterprise multi-team setup |

---

## Skill Versioning

Both platforms use semantic versioning:
- **MAJOR** (1.0.0 → 2.0.0): Breaking changes
- **MINOR** (2.0.0 → 2.1.0): New features (backward compatible)
- **PATCH** (2.1.0 → 2.1.1): Bug fixes

**Always pin to explicit versions** (don't float to "latest").

---

## Best Practices

1. **Keep skills focused** — One domain per skill (not "everything-about-finance")
2. **Keep instructions concise** — SKILL.md under 500 lines
3. **Move detailed docs to resources** — References loaded on demand
4. **Version intentionally** — Bump MAJOR only for breaking changes
5. **Review skills like dependencies** — Skills run in agents; treat as security-sensitive

---

## Summary

| Question | Answer |
|----------|--------|
| **What is a skill?** | Reusable package of behavioral guidance (instructions + references + optional scripts) |
| **When to use?** | Multiple agents need same domain expertise or guidance |
| **Why to use?** | Single source of truth, easier maintenance, versioning, audit trail |
| **MAF or Foundry?** | MAF for local projects, Foundry for shareable enterprise skills |

**Next**: Learn about [Knowledge & RAG](./09-KNOWLEDGE-AND-RAG.md) — grounding agents in data to prevent hallucinations.
