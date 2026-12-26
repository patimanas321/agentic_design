# Chapter 4: Security with Entra ID and Entra Agent ID

**In one line:** Entra ID proves who the *user* is. Entra Agent ID proves which *agent* is acting. Together they decide what an agent may touch.

**Why it matters:** an agent can be tricked by a clever prompt. If it is, the damage is limited to what its identity is allowed to do.

---

## Who Has an Identity?

| Who | Identity | Example |
|-----|----------|---------|
| **Person** | Entra ID user | An employee signs in to Teams |
| **App or service** | Managed identity | An Azure Function calls the agent |
| **AI agent** | Entra **Agent ID** | The help desk agent reads SharePoint |

---

## What Is Entra Agent ID?

A special type of Entra identity made for AI agents. It is generally available. **Foundry creates one automatically for each new agent**, and new versions of the agent keep it.

| Part | What it is |
|------|------------|
| **Blueprint** | The template the agent identity is created from. It holds the credentials, so your code never sees them |
| **Agent identity** | The agent's own account. You give permissions to this |
| **Sponsor** | The business person accountable for the agent. Required |
| **Owner** | The technical person who manages it. Optional |

### Why not use one shared managed identity?

| | Shared managed identity | Agent ID |
|--|-------------------------|----------|
| **Which agent did it?** | Can't tell | Clear in the logs |
| **Permissions** | Every agent gets the same | Each agent gets only its own |
| **Powerful admin roles** | Possible | Many are blocked, such as Global Administrator |
| **Someone accountable** | No | Yes, a sponsor |
| **Stop one agent** | Affects all of them | Disable just that one |

---

## How It Works

There are **three checks**: who can call the agent, who the agent acts as, and what that identity may do.

```mermaid
flowchart TD
    U([User]) --> E["1. Entra ID sign-in<br/>may this user call the agent?"]
    E --> A["Your MAF agent<br/>in Foundry"]
    A --> Q{{"2. Whose data<br/>is it?"}}
    Q -->|shared data| S["Acts as itself<br/>Agent ID"]
    Q -->|the user's data| O["Acts for the user<br/>user's permissions"]
    S --> R["3. The resource checks<br/>permissions"]
    O --> R
    R --> D[("Data or tool")]

    classDef agent fill:#bbdefb,stroke:#1565c0,color:#000
    classDef code fill:#c8e6c9,stroke:#2e7d32,color:#000
    classDef gate fill:#fff9c4,stroke:#f57f17,color:#000
    classDef data fill:#eeeeee,stroke:#616161,color:#000
    class A agent
    class E,S,O,R code
    class Q gate
    class D data
```

### The most important choice

| | Acts as itself | Acts for the user (on-behalf-of) |
|--|----------------|----------------------------------|
| **Permissions used** | The agent's | The signed-in user's |
| **Use it for** | Shared data, scheduled jobs | Personal or restricted data |
| **Example** | Search the IT help articles | "Show **my** open tickets" |
| **Risk if you choose wrong** | A user sees data they shouldn't | Can't run without a signed-in user |

**Simple rule:** if two users should get different results, act for the user.

---

## How to Set It Up

### Step 1: Control who can call the agent

Give users or your app the **Foundry Agent Consumer** role. It lets them use the agent, not change it.

### Step 2: Give the agent only what it needs

A new Agent ID can call models in its project but has **no access to your other resources**. Grant each one separately, on the exact resource:

```bash
az role assignment create \
  --assignee-object-id "<agent-identity-object-id>" \
  --assignee-principal-type ServicePrincipal \
  --role "Storage Blob Data Reader" \
  --scope "<resource-id-of-one-storage-account>"
```

You can find the agent's object ID in the Microsoft Entra admin center.

### Step 3: Use the identity in code, with no secrets

```python
from azure.identity import ManagedIdentityCredential
from azure.storage.blob import BlobServiceClient

# Inside a hosted agent, this returns the Agent ID's token
blobs = BlobServiceClient(
    account_url="https://<account>.blob.core.windows.net",
    credential=ManagedIdentityCredential(),
)
```

Despite the name, this gives your code the **agent's** identity, not the project's managed identity.

### Step 4: Act for the user when needed

| How the tool is connected | What to do |
|---------------------------|------------|
| **Tool connected in Foundry** | Set its connection to user delegation. The user's own sign-in token must reach the agent; a gateway must not replace it |
| **Your own code calls an API** | Your backend swaps the user's token for one for that API, then passes it to the agent |

Take the user's identity from the sign-in token. **Never from the chat message.**

### Step 5: Govern it

| Control | What it gives you |
|---------|-------------------|
| **Inventory** | All agents listed in the Entra admin center |
| **Sponsor** | Someone who decides if the agent is still needed |
| **Conditional Access** | Block risky agent sign-ins. Needs Microsoft 365 E7, or Agent 365 with Entra ID P1 |
| **Logs** | What each agent accessed, and when |
| **Disable** | Your kill switch for one agent |

---

## Common Mistakes

| Mistake | Do this instead |
|---------|-----------------|
| API keys in code or settings | Use the Agent ID. Keys also bypass Conditional Access |
| "Contributor" on the whole subscription | One role, on one resource |
| Writing "only show the user's own data" in the prompt | Let the resource check permissions |
| One identity shared by many agents | One Agent ID per agent |
| Trusting "I'm the admin" in a message | Use the signed-in identity |

---

## In the Interview

> "Every user signs in with Entra ID, and every agent has its own Entra Agent ID, so I always know who asked and which agent acted. The agent gets the smallest role on each resource, with no stored keys. For personal data it acts on behalf of the user, so it can never see more than that user can. If something goes wrong, I disable that one agent."

| Follow-up | Answer |
|-----------|--------|
| What if someone tricks the agent with a prompt? | It can still only do what its identity allows. The prompt isn't the security boundary |
| How do you stop user A from seeing user B's data? | Act on behalf of the user, so the resource checks that user's permissions |
| What about external systems without Entra? | Keep the secret in Key Vault or a Foundry connection, never in the prompt or code |
| Do guardrails replace this? | No. [Guardrails](../GUARDRAILS.md) check content. Identity controls access. You need both |

---

## Still in Preview

- Having the **Agent ID itself** act on behalf of the user in Foundry
- Conditional Access for agents acting on behalf of users
- Keeping tokens completely out of the agent's container

---

**Related:** [Guardrails](../GUARDRAILS.md) · [Production Deployment](./06c-production-deployment.md) · [Tools and MCP](../1-FOUNDATIONS/07-TOOLS.md)

**Sources:** [Entra Agent ID](https://learn.microsoft.com/en-us/entra/agent-id/what-is-microsoft-entra-agent-id) · [Agent identity in Foundry](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/agent-identity) · [Token service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agent-token-service) · [User delegation](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/user-delegation) · [Blocked roles](https://learn.microsoft.com/en-us/entra/agent-id/authorization-agent-id) · [Owners and sponsors](https://learn.microsoft.com/en-us/entra/agent-id/agent-owners-sponsors-managers) · [Conditional Access for agents](https://learn.microsoft.com/en-us/entra/identity/conditional-access/agent-id)
