# 10. Security and Identity

**Entra ID proves who the user is. Entra Agent ID proves which agent is acting.** A tricked agent can only do what its identity allows.

| Who | Identity |
|-----|----------|
| **Person** | Entra ID user |
| **App or function** | Managed identity |
| **Agent** | Entra **Agent ID**, created by Foundry for each new agent |

**Why an Agent ID?** Its own permissions, clear logs, a named business **sponsor**, powerful admin roles blocked, and you can switch off one agent.

## Three checks

```mermaid
flowchart TD
    U([User]) --> E["1. Sign-in<br/>may they use this agent?"]
    E --> A["Agent"]
    A --> Q{{"2. Whose data?"}}
    Q -->|shared| S["Acts as itself"]
    Q -->|the user's| O["Acts for the user"]
    S --> R["3. The resource checks<br/>permissions"]
    O --> R

    classDef agent fill:#bbdefb,stroke:#1565c0,color:#000
    classDef code fill:#c8e6c9,stroke:#2e7d32,color:#000
    classDef gate fill:#fff9c4,stroke:#f57f17,color:#000
    class A agent
    class E,S,O,R code
    class Q gate
```

| | Acts as itself | Acts for the user |
|--|----------------|-------------------|
| **Permissions** | The agent's | The signed-in user's |
| **Example** | Search IT help articles | "Show **my** tickets" |

**Rule:** if two users should get different results, act for the user.

## Setup

1. Users get the **Foundry Agent Consumer** role: they can use the agent, not change it.
2. The agent gets the smallest role, on one resource.
3. No stored keys. Secrets for outside systems go in Key Vault.
4. The agent may connect only to approved addresses.
5. Every agent has a sponsor, logs and an off switch.

## What goes wrong

- "Only show the user's own data" written in the prompt: the resource must check it
- One identity shared by many agents
- Trusting "I'm the admin" in a message

**Still in preview:** the Agent ID itself acting for a user. **Extra licence:** Conditional Access for agents.

> **Say:** "The prompt isn't the security boundary. Identity is. For personal data, the agent acts for the user, so it can't see more than they can."
