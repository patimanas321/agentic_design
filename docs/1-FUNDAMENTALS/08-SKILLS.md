# Module 1.8: Skills - Reusable Behavioral Guidance

## What Are Skills?

**Skills** are reusable, versioned packages of behavioral guidance that decouple instructions from agent code. They follow the open **Agent Skills** specification (https://agentskills.io) and are supported by both:
- **Microsoft Agent Framework (MAF)** — for agentic apps using MAF SDKs
- **Azure AI Foundry** — for hosted agents in Foundry platform

A skill is fundamentally a folder containing:
- `SKILL.md` - Required metadata + instructions
- Supporting files (optional): scripts/, references/, assets/

---

## MAF Skills vs. Foundry Skills: Key Differences

While both platforms implement the same **Agent Skills specification**, they differ in deployment and integration:

| Aspect | MAF (Agent Framework) | Azure AI Foundry |
|--------|----------------------|------------------|
| **Where Skills Live** | Local filesystem or Git repo | Foundry platform (serverless) |
| **Discovery Model** | File-based (filesystem paths) or class-based (NuGet/PyPI packages) | Portal UI or SDK calls |
| **Context Efficiency** | Progressive disclosure: advertise (~100 tokens) → load on demand (~500-5000 tokens) | Same progressive disclosure model |
| **Skill Activation** | SkillsProvider via context providers | Prompt Agent definition |
| **Skill Sources** | File-based, Code-defined, Class-based, MCP-based | Reference from Prompt Agent |
| **Script Execution** | Executed within agent's runtime (sandboxed) | Limited support, primarily for validation |
| **Distribution** | NuGet packages (C#) or PyPI packages (Python) | Foundry marketplace/governance |
| **Best For** | Local/on-prem agents, rapid iteration, teams sharing code | Hosted agents, enterprise governance, 100+ agents |
| **Example Flow** | Load skills from `./skills/` → instantiate provider → add to agent context | Reference skill by name+version → agent loads from Foundry platform |

### MAF Skills Example

```python
# MAF: File-based skills discovery
from pathlib import Path
from agent_framework import SkillsProvider, create_harness_agent

agent = create_harness_agent(
    client=client,
    agent_instructions="Use skills to handle customer support.",
    skills_paths=Path("./skills"),  # Discovers all SKILL.md files
    auto_approval_rules=[SkillsProvider.read_only_tools_auto_approval_rule],
)

session = agent.create_session()
result = await agent.run("Customer wants a refund", session=session)
# Agent loads skill from ./skills/escalation-policy/SKILL.md on demand
```

### Foundry Skills Example

```python
# Foundry: Skills referenced by name and version
from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import SkillReference

client = AIProjectClient.from_connection_string(...)

agent = client.agents.create(
    name="support-agent-v2",
    model="gpt-4",
    instructions="You are a customer support agent.",
    skills=[
        SkillReference(name="escalation-policy", version="2.1.0"),
        SkillReference(name="gdpr-compliance", version="1.0.0"),
    ]
)
# Skills are stored in Foundry; agent references by name+version
```

---

### Skills vs. Tools: Core Distinction

| Aspect | Skills | Tools |
|--------|--------|-------|
| **Purpose** | Guide HOW agents think/behave | Enable WHAT agents can do |
| **Storage** | Skill.md (Markdown instructions) | MCP servers or APIs |
| **Execution** | Injected into prompts/context | Called by agent at runtime |
| **Versioning** | Centralized, immutable versions | Individual per tool |
| **Reusability** | Cross-cutting (100+ agents) | Action-specific |
| **Example** | "Always cite sources for financial advice" | "Query customer database" |

---

## Why Skills Matter: The Problem

### Traditional Approach ❌

Guidance hardcoded in every agent definition:

```python
# Every agent duplicates the same instructions
saas_agent = PromptAgentDefinition(
    model="gpt-4",
    instructions="""
    You are a SaaS support agent.
    
    ESCALATION RULES:
    - Refunds over $500 need manager approval
    - Follow GDPR for data requests
    - Document everything
    - Acknowledge within 2 hours
    
    TONE:
    - Be empathetic and professional
    - Avoid technical jargon
    
    SAFETY:
    - Never disclose other customers' data
    - Never promise guarantees
    """
)

# Same rules duplicated for mobile agent...
mobile_agent = PromptAgentDefinition(
    model="gpt-4",
    instructions="""
    You are a Mobile App support agent.
    
    ESCALATION RULES:
    - Refunds over $500 need manager approval
    - Follow GDPR for data requests
    ...
    """
)
```

**Problems**:
- **Duplication**: Rules copied across 50+ agent definitions
- **Maintenance nightmare**: GDPR rule changes? Update 50+ files
- **No audit trail**: Can't track who changed what, when
- **Implicit versioning**: No way to rollback or A/B test changes
- **Governance gap**: Domain experts can't update without engineer access

### Skills Solution ✅

Centralize guidance, reference by version:

```python
# Reference shared skills - no duplication
saas_agent = PromptAgentDefinition(
    model="gpt-4",
    instructions="You are a SaaS support agent.",
    skills=[
        SkillReference(name="escalation-policy", version="2.1.0"),
        SkillReference(name="gdpr-compliance", version="1.0.0"),
        SkillReference(name="tone-empathetic", version="1.0.0"),
    ]
)

mobile_agent = PromptAgentDefinition(
    model="gpt-4",
    instructions="You are a Mobile App support agent.",
    skills=[
        SkillReference(name="escalation-policy", version="2.1.0"),
        SkillReference(name="gdpr-compliance", version="1.0.0"),
        SkillReference(name="tone-empathetic", version="1.0.0"),
    ]
)
```

**Benefits**:
- ✅ Single source of truth for each behavioral rule
- ✅ Update once, affects all agents immediately
- ✅ Full audit trail: version history + who changed what
- ✅ Explicit versioning: easy rollback or A/B testing
- ✅ Governance: domain experts manage skills in Foundry, engineers reference them

---

## SKILL.md Format: The Standard

Skills follow the **open Agent Skills specification**. Every skill has this structure:

```
my-skill/
├── SKILL.md              # Required: metadata + instructions
├── scripts/              # Optional: executable code
│   └── helper.py
├── references/           # Optional: documentation
│   └── policy-details.md
└── assets/              # Optional: templates, resources
    └── template.json
```

### SKILL.md Anatomy

```markdown
---
name: escalation-policy
description: Support escalation procedures, approval thresholds, and documentation requirements.
---

# Support Escalation Policy

[Markdown instructions here - becomes the agent's behavioral guidance]
```

### YAML Frontmatter - Official Specification

| Field | Required | Rules | Example |
|-------|----------|-------|---------|
| `name` | **Yes** | Lowercase, numbers, hyphens only. Max 64 chars. Pattern: `^[a-z0-9]([a-z0-9\-]*[a-z0-9])?$` | `escalation-policy` |
| `description` | **Yes** | Max 1024 chars. Must describe WHAT + WHEN. Foundry uses this for discovery. | "Escalation procedures and approval thresholds" |
| `license` | No | License name or reference | `MIT` or `proprietary` |
| `compatibility` | No | Environment requirements | "Requires GDPR data handling capability" |
| `metadata` | No | Arbitrary key-value pairs | `author: "support-team"` |
| `allowed-tools` | No | Pre-approved tools (experimental) | `query-database run-script` |

---

## Progressive Disclosure: Context Efficiency

Both MAF and Foundry implement **progressive disclosure** — agents load only the skill detail they need, when they need it. This keeps the context window lean:

```
Stage 1: Advertise (~100 tokens per skill)
┌─────────────────────────────────────────┐
│ Agent sees: skill names + descriptions  │
│ in system prompt at startup              │
└──────────────┬──────────────────────────┘
               │ (task matches skill domain)
               ▼
Stage 2: Load (500-5,000 tokens)
┌─────────────────────────────────────────┐
│ Agent calls: load_skill or retrieves     │
│ SKILL.md file → full instructions injected
└──────────────┬──────────────────────────┘
               │ (need more detail)
               ▼
Stage 3: Read Resources (variable)
┌─────────────────────────────────────────┐
│ Agent calls: read_skill_resource         │
│ Fetches references/, templates/, FAQs    │
│ only when explicitly needed              │
└──────────────┬──────────────────────────┘
               │ (need executable code)
               ▼
Stage 4: Run Scripts (MAF only)
┌─────────────────────────────────────────┐
│ Agent calls: run_skill_script            │
│ Executes validation/processing code      │
│ (not supported in Foundry Prompt Agents) │
└─────────────────────────────────────────┘
```

**Example**:
- 10 skills registered → ~1,000 tokens overhead at startup
- Task requires 3 skills → ~5,000 tokens for full SKILL.md content
- vs. injecting all skills upfront → ~50,000 tokens wasted!

---

### Real Example: Complete SKILL.md

```markdown
---
name: customer-support-escalation
description: Escalation procedures for customer support tickets including approval thresholds, documentation requirements, and SLA management.
license: proprietary
compatibility: "Azure support system required. GDPR data handling certification needed."
metadata:
  author: support-team
  last-updated: "2026-12-01"
  owner-email: support@company.com
---

# Customer Support Escalation

## Overview
This skill guides support agents on when and how to escalate customer issues to managers.

## When to Escalate

Escalate immediately when ANY of these conditions apply:

1. **Financial Impact**
   - Refund requested > $500
   - Charge adjustment > $1,000
   - Potential revenue impact > $10,000

2. **Legal/Compliance**
   - Customer mentions regulatory issue (GDPR, CCPA, HIPAA)
   - Data deletion/correction request
   - Third-party involved (lawyer, regulator)

3. **Customer Risk**
   - Customer has 3+ prior escalations (repeat issue)
   - Customer has executive title (VP, Director, C-level)
   - Negative public social media threat

4. **Technical Severity**
   - System outage affecting 100+ customers
   - Security/data breach reported
   - Critical business function unavailable > 1 hour

## Escalation Process

**Step 1: Acknowledge (Immediate)**
"I understand this needs immediate attention. I'm connecting you with my manager who can authorize this. Expected response time: 2 hours."

**Step 2: Document**
- Create ticket with escalation reason
- Link any supporting evidence/screenshots
- Note customer sentiment (angry, concerned, neutral)
- Record attempted resolutions

**Step 3: Notify Manager**
- Assign to manager queue (priority: HIGH if financial, CRITICAL if legal)
- Ping manager in Slack: "New escalation: {reason} | Customer: {name} | Link: {ticket-url}"

**Step 4: Set SLA**
- Financial/Customer Risk: 2-hour response SLA
- Legal/Compliance: 1-hour response SLA
- During off-hours: Trigger on-call manager

**Step 5: Follow Up**
- If manager doesn't respond in SLA, escalate to director
- Keep customer updated hourly (at minimum)
- Document resolution and lessons learned

## Never Do

- ❌ Promise refunds without manager approval
- ❌ Admit fault or liability ("It's our bug")
- ❌ Escalate during off-hours without on-call approval
- ❌ Share other customer's information
- ❌ Ignore compliance keywords (GDPR, legal, lawyer, court)

## Good Examples

**Customer**: "Can you refund me $600? I'm not satisfied with your product."
**Agent**: "I completely understand your frustration. For refund requests over $500, I need manager approval. Let me start that process now. You can expect a response within 2 hours. Here's your ticket number: #12345."

**Customer**: "Your system crashed and lost my data. I'm calling my lawyer."
**Agent**: "I sincerely apologize for this. This is a serious matter that needs immediate investigation. I'm escalating to our legal and engineering teams right now. I'll personally ensure someone reaches you within 1 hour. Your escalation ID: ESC-98765."

**Customer**: "I need to delete all my personal data for GDPR compliance."
**Agent**: "I'll help you with that. Data deletion requests are handled by our compliance team to ensure proper procedures. I'm connecting you with them now. They'll reach you within 1 hour. Reference: GDPR-DELETE-54321."

## References

- [GDPR Data Handling Policy](./gdpr-policy.md)
- [Refund Authority Matrix](./refund-matrix.md)
- [Manager Escalation Queue](https://company-support.zendesk.com/escalations)
```

---

## Deployment Models: MAF vs. Foundry

Both platforms support skills, but they differ in how skills are deployed and discovered. Here's a comparison of deployment models:

### MAF: File-Based & Class-Based Skills

**How MAF Discovers Skills**:
1. **File-based**: Filesystem paths containing SKILL.md directories
2. **Code-defined**: Inline skills defined in `InlineSkill` class
3. **Class-based**: Packaged as NuGet (.NET) or PyPI (Python) packages
4. **MCP-based**: Skills exposed via MCP servers

**MAF Deployment Example**:

```python
# File-based discovery (most common)
from pathlib import Path
from agent_framework import SkillsProvider, create_harness_agent

agent = create_harness_agent(
    client=client,
    agent_instructions="Use skills to handle customer support.",
    skills_paths=Path("./skills"),  # Agent discovers all SKILL.md files
    auto_approval_rules=[SkillsProvider.read_only_tools_auto_approval_rule],
)

session = agent.create_session()
result = await agent.run("Customer wants a refund", session=session)

# Agent workflow:
# 1. Loads all skills from ./skills/ at startup
# 2. Advertises skill names (~100 tokens each)
# 3. When task matches a skill, calls load_skill tool
# 4. SKILL.md injected into context
# 5. If skill has resources, calls read_skill_resource
# 6. If skill has scripts, calls run_skill_script (agent approves)
```

**Class-Based Skills (MAF)**:

```python
# Package skills as reusable Python classes
from agent_framework.skills import ClassSkill

class EscalationPolicySkill(ClassSkill):
    @property
    def name(self) -> str:
        return "escalation-policy"
    
    @property
    def description(self) -> str:
        return "Escalation procedures for support tickets"
    
    @property
    def instructions(self) -> str:
        return """
        [Full SKILL.md content here]
        When refund > $500, escalate to manager.
        """

# Distribute as PyPI package
# pip install my-company-escalation-skill

# Consumer code
from my_company.skills import EscalationPolicySkill

agent = create_harness_agent(
    client=client,
    skills_sources=[ClassSkillsSource([EscalationPolicySkill()])],
)
```

---

### Foundry: Reference-Based Skills (Three Modes)

Foundry supports three distinct modes for deploying skills based on your use case.

### Mode 1: Reference from Prompt Agent (Copilot Harness)

**What**: Add skill references directly to agent definition in Foundry portal or via SDK.

**When to use**:
- Building config-based agents (no code)
- Skill discovery: agent can decide whether to activate
- Quick integration

**How it works**:
1. Create skill in Foundry
2. Create Prompt Agent with Copilot harness
3. Add skill references to agent definition
4. Agent loads skill names at startup
5. When relevant, agent loads full SKILL.md content

**Official Python Example**:
```python
from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import SkillReference

client = AIProjectClient.from_connection_string(...)

# Step 1: Reference skill in agent
agent = client.agents.create(
    name="support-agent-v2",
    model="gpt-4",
    instructions="You are a customer support agent.",
    skills=[
        SkillReference(name="customer-support-escalation", version="2.1.0"),
        SkillReference(name="tone-empathetic", version="1.0.0"),
        SkillReference(name="gdpr-compliance", version="1.0.0"),
    ]
)

# Step 2: Invoke agent
response = client.agents.invoke(
    agent_id=agent.id,
    user_message="Customer wants a $600 refund and mentioned GDPR"
)

# Agent orchestration:
# 1. Loads skill names: escalation-policy, tone-empathetic, gdpr-compliance
# 2. Decides which skills to activate based on message content
# 3. Loads escalation-policy SKILL.md → injects into context
# 4. Loads gdpr-compliance SKILL.md → injects into context
# 5. Generates response following both skills' guidance
```

**Token efficiency**: Only skill names (~100 tokens) loaded at startup. Full SKILL.md (~500-5000 tokens) loaded only when needed.

---

### Mode 2: Attach to Toolbox (MCP Skills Extension - Preview)

**What**: Add skills to toolbox version so MCP clients can discover them alongside tools.

**When to use**:
- Building toolboxes with both tools + skills
- MCP clients (compatible agents, Copilot harness)
- Distributing skills to multiple projects/teams

**How it works**:
1. Create skill in Foundry
2. Create toolbox
3. Add both tools AND skills to toolbox
4. MCP clients call `skills/list` to discover skills
5. MCP clients call `skills/get` to retrieve specific skill
6. Client loads SKILL.md and supporting files as needed

**Official Python Example**:
```python
from azure.ai.projects.models import ToolboxSkillReference, ToolboxMCPToolReference

client = AIProjectClient.from_connection_string(...)

# Create toolbox with both tools and skills
toolbox = client.toolboxes.create_version(
    name="support-toolbox",
    description="Complete support toolkit with tools + behavioral skills",
    tools=[
        ToolboxMCPToolReference(type="mcp", uri="...")  # Tools go here
    ],
    skills=[
        ToolboxSkillReference(name="customer-support-escalation", version="2.1.0"),
        ToolboxSkillReference(name="tone-empathetic", version="1.0.0"),
        ToolboxSkillReference(name="gdpr-compliance"),  # Omit version → follows default_version
    ]
)

# MCP client discovery flow:
# 1. Client calls: GET /mcp/resources/skills/list
#    Returns: ["customer-support-escalation", "tone-empathetic", "gdpr-compliance"]
#
# 2. User approves "customer-support-escalation"
#
# 3. Client calls: GET /resources/skills/customer-support-escalation
#    Returns: SKILL.md + file manifest
#
# 4. Client verifies file integrity (sizes, digests)
#
# 5. Client loads SKILL.md into agent context
```

**Key point**: Skills attached to toolbox are **preview feature**. File manifest requires verification for security.

---

### Mode 3: Direct Injection for Hosted Agents

**What**: Download skills from Foundry into agent project directory. Skills injected as system instructions at startup.

**When to use**:
- Building hosted agents (code-based)
- Bundling specific skill versions with agent
- Wanting full control over versions (no dynamic linking)
- Local development before uploading to Foundry

**How it works**:
1. Create skill in Foundry
2. Use `azd` or SDK to download skill
3. Place in agent project (e.g., `./skills/`)
4. Agent reads SKILL.md files at startup
5. Content injected as extra system instructions for each session

**Official Project Structure**:
```
my-hosted-agent/
├── agent.py                    # Agent code
├── requirements.txt
└── skills/                     # Downloaded skills
    ├── customer-support-escalation/
    │   ├── SKILL.md           # Injected at startup
    │   ├── scripts/
    │   └── references/
    ├── tone-empathetic/
    │   └── SKILL.md
    └── gdpr-compliance/
        └── SKILL.md
```

**Official Python Example**:
```python
# 1. Download skills using azd CLI
# azd ai skill download customer-support-escalation --version 2.1.0 --dest ./skills/

# 2. Agent reads and injects at startup
from azure.ai.projects import AIProjectClient

client = AIProjectClient.from_connection_string(...)

# Load skill content from local files
def load_skills_from_disk(skills_dir: str) -> str:
    """Read all SKILL.md files and combine into single instruction string."""
    combined = ""
    for skill_folder in os.listdir(skills_dir):
        skill_md = os.path.join(skills_dir, skill_folder, "SKILL.md")
        if os.path.exists(skill_md):
            with open(skill_md) as f:
                combined += f.read() + "\n\n"
    return combined

skills_content = load_skills_from_disk("./skills/")

# 3. Create agent with injected skills
agent = client.agents.create(
    name="support-agent-deployed",
    model="gpt-4",
    instructions=f"""You are a support agent.

{skills_content}"""  # Skills injected directly
)

# 4. Each session gets full skill content in system prompt
# No dynamic loading - everything bundled at deploy time
```

**Benefit**: Complete control, no runtime dependency on Foundry Skills API.

---

## Skill Versioning & Governance Workflow

### Semantic Versioning

Skills follow semantic versioning (MAJOR.MINOR.PATCH):
- **MAJOR** (1.0.0 → 2.0.0): Breaking changes (new required fields, behavior change)
- **MINOR** (2.0.0 → 2.1.0): Backward-compatible additions (new examples, clarifications)
- **PATCH** (2.1.0 → 2.1.1): Bug fixes (typos, clarifications)

### Production Workflow

```
1. Author
   └─ Update SKILL.md content
        ↓
2. Create New Version
   └─ Skill 2.1.0 created (immutable snapshot)
   └─ Skill 2.0.0 still live (unchanged)
        ↓
3. Test
   └─ Deploy 2.1.0 to 5 dev agents
   └─ Verify behavior, measure quality
        ↓
4. Promote
   └─ Set Skill 2.1.0 as default_version
   └─ All agents using "latest" → now get 2.1.0
   └─ Agents pinning 2.0.0 → unchanged
        ↓
5. Monitor
   └─ Track metrics: quality, compliance, errors
   └─ Rollback to 2.0.0 if needed
```

### Version Pinning (Best Practice)

Always pin to explicit versions:

```python
# ✅ Good: Explicit version
agent = PromptAgentDefinition(
    model="gpt-4",
    skills=[
        SkillReference(name="escalation-policy", version="2.1.0"),  # Pinned
        SkillReference(name="gdpr-compliance", version="1.0.0"),    # Pinned
    ]
)

# ❌ Avoid: Float to latest (unpredictable)
agent = PromptAgentDefinition(
    model="gpt-4",
    skills=[
        SkillReference(name="escalation-policy"),  # Might jump to 3.0.0 unexpectedly
    ]
)
```

---

## Best Practices for Skills

### 1. Keep Skills Focused
One behavioral concern per skill:

```
✅ Good:
- escalation-policy (when/how to escalate)
- tone-empathetic (empathy in responses)
- gdpr-compliance (GDPR data handling)
- refund-authority (approval thresholds)

❌ Bad:
- everything-about-support (too broad)
- customer-interactions (vague)
- rules (not descriptive)
```

### 2. Write Clear Examples
Examples teach behavior better than rules:

```markdown
## Good Example

**Customer**: "Your system crashed and lost my important data. What are you going to do about it?"

**Agent**: "I sincerely apologize for this. I understand how critical this is. Here's what I'm doing:
1. I've escalated this to our engineering team immediately (Ticket: ESC-12345)
2. Our head of engineering will personally investigate
3. You'll hear back within 1 hour with an update
4. We're reviewing our backup procedures to prevent this"

**Why this works**:
- Acknowledges severity without admitting fault
- Provides concrete timeline (1 hour SLA)
- Shows transparency (escalation ticket)
- Takes ownership of communication (not just problem)

## Bad Example

**Customer**: "Your system crashed and lost my important data. What are you going to do about it?"

**Agent**: "Let me check with my boss."

**Why this fails**:
- Vague timeline
- No sense of urgency or seriousness
- Doesn't demonstrate empathy
```

### 3. Document Dependencies
Skills can depend on other skills:

```yaml
---
name: escalation-policy
description: Escalation procedures and approval thresholds
dependencies:
  gdpr-compliance: ">=1.0.0"      # Requires GDPR skill v1+
  tone-empathetic: "^1.0.0"       # Compatible with 1.x, not 2.x
  financial-authority: ">=2.0.0"  # Requires new authority matrix
---
```

### 4. Version Strategically
When to create new versions:

**MAJOR version** (escalation 1.0 → 2.0):
- Change escalation thresholds ($500 → $1000 refund limit)
- Remove step from process
- Add required approval level

**MINOR version** (escalation 1.0 → 1.1):
- Add new escalation trigger (new customer segment)
- Clarify existing example
- Add new SLA for specific case
- Extend references

**PATCH version** (escalation 1.1 → 1.1.1):
- Fix typo in example
- Clarify wording
- Update date

### 5. Test Before Promotion
Create rollout checklist:

```
Checklist: Promote escalation-policy from 1.1.0 to default_version

Pre-promotion (staging):
□ Deploy 1.1.0 to 5 dev agents
□ Run 20 test conversations per agent
□ Verify: Quality score, compliance errors, SLA adherence
□ Compare to 1.0.0 baseline
□ Get sign-off from support manager

Promotion:
□ Set 1.1.0 as default_version
□ Notify all teams (slack, email)
□ Monitor agents for 24 hours

Post-promotion (monitoring):
□ Track quality metrics
□ Track SLA compliance
□ Track customer satisfaction
□ Ready to rollback if issues detected
```

---

## Real-World Example: Building Coherent Skills

### Scenario
You're building support agents for a SaaS company. You have 50+ agents across 3 teams (SaaS, Mobile, Enterprise). They all need:
- Consistent escalation behavior
- GDPR compliance
- Professional but warm tone

### Traditional Approach ❌
Each team hardcodes instructions → 150 copies of the same rules → nightmare when things change.

### Skills-Based Approach ✅

**Step 1: Create Reusable Skills (Once)**

```
skills/
├── escalation-policy/
│   └── SKILL.md                (Shared by all teams)
├── gdpr-compliance/
│   └── SKILL.md                (Shared by all teams)
├── tone-professional/
│   └── SKILL.md                (Shared by all teams)
├── saas-workflows/
│   └── SKILL.md                (SaaS-specific only)
├── mobile-workflows/
│   └── SKILL.md                (Mobile-specific only)
└── enterprise-workflows/
    └── SKILL.md                (Enterprise-specific only)
```

**Step 2: Configure Agents (Lightweight)**

```python
# SaaS team
saas_agent = PromptAgentDefinition(
    name="saas-support-agent",
    model="gpt-4",
    instructions="You are a SaaS support agent.",
    skills=[
        SkillReference(name="escalation-policy", version="2.1.0"),
        SkillReference(name="gdpr-compliance", version="1.0.0"),
        SkillReference(name="tone-professional", version="1.0.0"),
        SkillReference(name="saas-workflows", version="1.0.0"),
    ]
)

# Mobile team
mobile_agent = PromptAgentDefinition(
    name="mobile-support-agent",
    model="gpt-4",
    instructions="You are a Mobile App support agent.",
    skills=[
        SkillReference(name="escalation-policy", version="2.1.0"),
        SkillReference(name="gdpr-compliance", version="1.0.0"),
        SkillReference(name="tone-professional", version="1.0.0"),
        SkillReference(name="mobile-workflows", version="1.0.0"),
    ]
)

# Enterprise team
enterprise_agent = PromptAgentDefinition(
    name="enterprise-support-agent",
    model="gpt-4",
    instructions="You are an Enterprise support agent.",
    skills=[
        SkillReference(name="escalation-policy", version="2.1.0"),
        SkillReference(name="gdpr-compliance", version="1.0.0"),
        SkillReference(name="tone-professional", version="1.0.0"),
        SkillReference(name="enterprise-workflows", version="2.0.0"),
    ]
)
```

**Step 3: Update GDPR Rules (Once)**

GDPR regulations change → Update `gdpr-compliance/SKILL.md` once → Create version 1.1.0 → Test on dev agents → Promote to default → ALL 50+ agents get the new rules automatically.

**Step 4: Monitor & Measure**

Foundry tracks:
- Which skills each agent uses
- Quality metrics per skill
- Compliance violations per skill
- Adoption of new skill versions

---

## Official SDK Integration

### Python SDK

```python
from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import SkillInlineContent, SkillReference

client = AIProjectClient.from_connection_string(...)

# Create skill from SKILL.md file
with open("skills/escalation/SKILL.md") as f:
    skill_content = f.read()

skill = client.skills.create(
    name="escalation-policy",
    description="Escalation procedures and approval thresholds",
    inline_content=SkillInlineContent(
        description="Escalation procedures and approval thresholds",
        instructions=skill_content
    )
)

# Reference skill in agent
agent = client.agents.create(
    name="support-agent",
    model="gpt-4",
    instructions="You are a support agent.",
    skills=[SkillReference(name="escalation-policy")]
)

# List all skills in project
skills = client.skills.list()
for skill in skills:
    print(f"{skill.name}: {skill.description}")
```

### Azure CLI (azd)

```bash
# Create skill from SKILL.md
azd ai skill create escalation-policy \
  --from-file ./skills/escalation/SKILL.md \
  --description "Escalation procedures"

# Reference skill in agent (via agent config)
azd ai agent create support-agent \
  --model gpt-4 \
  --skills escalation-policy gdpr-compliance tone-professional

# List skills
azd ai skill list

# Promote skill to default version
azd ai skill update escalation-policy --default-version 2.1.0
```

---

## Skills vs. Other Approaches

| Aspect | Skills | Fine-Tuning | RAG | Direct Instructions |
|--------|--------|-------------|-----|-------------------|
| **Reuse across agents** | ✅ Central (versioned) | ❌ Per-model | ✅ For knowledge | ❌ Duplicated |
| **Update cost** | Free (prompt tokens) | High ($) | Medium | Redeploy needed |
| **Update speed** | Immediate | Days | Immediate | Redeploy |
| **Audit trail** | ✅ Full version history | Limited | Implicit | None |
| **Governance** | ✅ Promote workflow | Manual | Implicit | Manual |
| **Best for** | Procedures, compliance, tone | Custom style/language | Factual knowledge | Simple cases |

---

## Summary & Next Steps

✅ Skills decouple behavioral guidance from agent code  
✅ Store centrally in Foundry with semantic versioning  
✅ Three deployment modes: Reference, Toolbox, Direct Injection  
✅ Promote through dev → staging → production  
✅ Reuse across 50+ agents with one-time updates  

**Recommended reading order**:
1. Next: [Knowledge & RAG](./09-KNOWLEDGE-AND-RAG.md) - Ground agents in data
2. Then: [Memory](./06-MEMORY.md) - Persist context across sessions
3. Finally: [Tools](./07-TOOLS.md) - Connect to external systems

**Official Resources**:
- [Agent Skills Specification](https://agentskills.io)
- [Azure Foundry Skills Documentation](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/skills)
- [Foundry SDK on GitHub](https://github.com/Azure/azure-sdk-for-python)
