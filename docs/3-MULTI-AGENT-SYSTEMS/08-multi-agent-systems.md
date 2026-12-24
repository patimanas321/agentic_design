# Module 3.2: 🏗️ Multi-Agent Systems Design

## ⚡ Scaling Beyond Single Agents

As problems become more complex, single agents hit limits. A customer service agent might need specialists: one for technical issues, one for billing, one for account management.

> **Key Insight**: Coordination overhead is worth paying when **specialization benefits exceed the cost of coordination**.

---

## 🏗️ Multi-Agent System Architectures

| Architecture | Coordination | Pros | Cons |
|---|---|---|---|
| **Flat** | Peer-to-peer negotiation | ✅ No bottleneck, flexible, resilient | ❌ Complex coordination, hard conflict resolution |
| **Hierarchical** | Manager directs others | ✅ Clear authority, global constraints, debuggable | ❌ Manager bottleneck, single point of failure |
| **Market-based** | Auction-based task allocation | ✅ Load balancing, self-organizing, scalable | ❌ Price calculation complex, suboptimal solutions |

---

```python
class HierarchicalMultiAgentSystem:
    def __init__(self, manager_agent, specialist_agents):
        self.manager = manager_agent
        self.specialists = {s.id: s for s in specialist_agents}
        self.task_queue = []
        self.results = {}
    
    def handle_customer_request(self, request):
        # Manager analyzes request
        classification = self.manager.classify_request(request)
        
        # Manager determines which specialist(s) needed
        required_specialists = self.manager.determine_specialists(classification)
        
        # Delegate to specialists
        sub_tasks = self.manager.decompose(request, required_specialists)
        
        for sub_task in sub_tasks:
            specialist = self.specialists[sub_task.assigned_to]
            result = specialist.execute(sub_task)
            self.results[sub_task.id] = result
        
        # Manager synthesizes results
        final_response = self.manager.synthesize(self.results)
        return final_response

class FlatMultiAgentSystem:
    def __init__(self, agents):
        self.agents = {a.id: a for a in agents}
        self.message_queue = []
    
    def handle_request(self, request):
        # Broadcast request to all agents
        for agent in self.agents.values():
            agent.on_message(request)
        
        # Agents negotiate and communicate
        while self.has_pending_messages():
            message = self.message_queue.pop(0)
            recipient = self.agents[message.recipient_id]
            recipient.on_message(message)
        
        # Collect consensus result
        return self.build_consensus()
    
    def build_consensus(self):
        """Agents have negotiated; find consensus"""
        positions = [agent.get_position() for agent in self.agents.values()]
        
        # Simple consensus: majority vote
        # In practice, could use more sophisticated voting
        common_position = max(set(positions), key=positions.count)
        return common_position
```

## Specialization Strategies

**Domain Specialization**: Each agent specializes in a domain. HR agent handles hiring, Finance agent handles budgets, Operations agent handles logistics.

**Strategy Specialization**: Each agent uses a different strategy. Rational agent that optimizes carefully, Fast agent that approximates quickly, Creative agent that generates novel solutions.

**Data Specialization**: Each agent sees different data. Privacy agent only sees anonymized data, Security agent sees logs, Product agent sees usage metrics.

## Communication Protocols

Agents need clear ways to communicate:

**Message Format**: Standardize what information is passed. What's the schema for a request? A response? An error?

**Asynchronous vs Synchronous**: Does Agent A wait for Agent B's response (synchronous) or keep working while waiting (asynchronous)?

**Failure Handling**: What if a message gets lost? What if an agent doesn't respond? Do you retry? Escalate?

```python
import asyncio
from agent_framework import Agent
from agent_framework.openai import OpenAIChatClient

# MAF agents maintain conversation history automatically
class MultiAgentSystem:
    def __init__(self) -> None:
        self.manager: Agent = Agent(
            client=OpenAIChatClient(),
            name="Manager",
            instructions="You manage and delegate tasks to specialist agents.",
        )
        
        self.technical_agent: Agent = Agent(
            client=OpenAIChatClient(),
            name="TechnicalSpecialist",
            instructions="You handle technical issues.",
        )
        
        self.billing_agent: Agent = Agent(
            client=OpenAIChatClient(),
            name="BillingSpecialist",
            instructions="You handle billing and account issues.",
        )
    
    async def handle_customer_request(self, request: str) -> dict:
        """Route customer request to appropriate specialist."""
        # Manager decides which specialist to route to
        manager_response = await self.manager.chat(
            f"Customer request: {request}\nWhich specialist should handle this?"
        )
        
        # Route to appropriate specialist
        if "technical" in manager_response.lower():
            response = await self.technical_agent.chat(request)
        elif "billing" in manager_response.lower():
            response = await self.billing_agent.chat(request)
        else:
            response = manager_response
        
        return {"routing": manager_response, "response": response}

# Hierarchical coordination in MAF
async def handle_hierarchical_request(request: str) -> dict:
    """Example of hierarchical multi-agent coordination."""
    manager = Agent(
        client=OpenAIChatClient(),
        name="Manager",
        instructions="You are a helpful manager directing specialist agents.",
    )
    specialist = Agent(
        client=OpenAIChatClient(),
        name="Specialist",
        instructions="You are a helpful specialist executing delegated tasks.",
    )
    
    # Manager analyzes and routes request
    routing_decision = await manager.chat(f"Analyze this request: {request}")
    
    # Specialist executes the task
    result = await specialist.chat(f"Request: {request}")
    
    return {"routing": routing_decision, "result": result}
```

## Conflict Resolution

When agents disagree, how do you resolve it?

**Voting**: Each agent gets a vote. Majority rules. Fair but can suppress minority insights.

**Authority-based**: One agent (manager or domain expert) decides. Clear but potentially wrong if that agent is mistaken.

**Debate**: Agents argue their position and try to convince others. The most persuasive argument wins. Transparent but time-consuming.

**Compromise**: Find middle ground. If one agent says "this will cost $1M" and another says "$2M", maybe $1.5M is the estimate. Reasonable but can combine bad estimates.

```python
import asyncio
from agent_framework import Agent
from agent_framework.openai import OpenAIChatClient

async def resolve_conflict_through_debate() -> dict:
    """Resolve project timeline estimate conflicts through structured debate."""
    # Create debater agents
    optimistic_agent = Agent(
        client=OpenAIChatClient(),
        name="Optimist",
        instructions="You are optimistic about project timelines. Argue why tasks will finish quickly.",
    )
    
    pessimistic_agent = Agent(
        client=OpenAIChatClient(),
        name="Pessimist",
        instructions="You are cautious about estimates. Argue why timelines need buffers.",
    )
    
    moderator = Agent(
        client=OpenAIChatClient(),
        name="Moderator",
        instructions="You facilitate debate and reach reasonable consensus.",
    )
    
    # Start debate
    optimistic_view = await optimistic_agent.chat(
        "Project timeline estimate: We can complete the API in 2 weeks"
    )
    
    pessimistic_view = await pessimistic_agent.chat(
        f"Optimist says: {optimistic_view}\nWhat are realistic risks?"
    )
    
    # Moderator synthesizes consensus
    consensus = await moderator.chat(
        f"Optimist: {optimistic_view}\nPessimist: {pessimistic_view}\nWhat's the realistic timeline?"
    )
    
    return {
        "optimistic": optimistic_view,
        "pessimistic": pessimistic_view,
        "consensus": consensus
    }
```

## Coordination Patterns

**Event-driven**: Agents react to events. When X happens, agents interested in X respond.

**Goal-driven**: Agents work toward shared goals. The system defines global objectives and agents coordinate to achieve them.

**Contract-based**: Agents make contracts with each other. "If you do X, I'll do Y."

**Publish-subscribe**: Agents publish information, others subscribe to what interests them.

```python
import asyncio
from agent_framework import Agent
from agent_framework.openai import OpenAIChatClient

async def setup_publish_subscribe_system() -> dict:
    """Setup publish-subscribe event system with multiple subscriber agents."""
    # Create subscriber agents
    subscriber_analytics = Agent(
        client=OpenAIChatClient(),
        name="Analytics",
        instructions="You process analytics events and report insights.",
    )
    
    subscriber_alerts = Agent(
        client=OpenAIChatClient(),
        name="AlertSystem",
        instructions="You monitor alerts and escalate critical issues.",
    )
    
    publisher = Agent(
        client=OpenAIChatClient(),
        name="EventPublisher",
        instructions="You publish system events.",
    )
    
    # Publish event
    event_message = "New event: User signup rate increased 50%. Database CPU at 85%."
    
    # All subscribers process the same event
    analytics_insight = await subscriber_analytics.chat(event_message)
    alert_response = await subscriber_alerts.chat(event_message)
    
    return {
        "event": event_message,
        "analytics_insight": analytics_insight,
        "alert_response": alert_response
    }
```

## Deadlock and Livelock Prevention

Multi-agent systems can get stuck:

**Deadlock**: Agent A waits for Agent B, who waits for Agent C, who waits for Agent A. Nothing happens.

**Livelock**: Agents keep responding to each other without making progress.

Solutions include timeouts, priority schemes, and deadlock detection.

```python
import asyncio
from agent_framework import Agent
from agent_framework.openai import OpenAIChatClient

async def prevent_deadlock_with_maf() -> dict:
    """Demonstrate safe coordination with timeout protection."""
    # Create coordination agents
    agent_a = Agent(
        client=OpenAIChatClient(),
        name="AgentA",
        instructions="Coordinate with Agent B on shared goals.",
    )
    
    agent_b = Agent(
        client=OpenAIChatClient(),
        name="AgentB",
        instructions="Coordinate with Agent A on shared goals.",
    )
    
    # Communication with timeout protection (5 second timeout)
    try:
        # Agent A initiates
        a_message = await asyncio.wait_for(
            agent_a.chat("I need coordination from Agent B. Ready?"),
            timeout=5.0
        )
        
        # Agent B responds
        b_message = await asyncio.wait_for(
            agent_b.chat(f"Agent A says: {a_message}\nI'm ready to coordinate."),
            timeout=5.0
        )
        
        return {
            "agent_a": a_message,
            "agent_b": b_message,
            "status": "coordination_successful"
        }
    except asyncio.TimeoutError:
        return {"status": "deadlock_detected", "error": "Coordination timeout"}
```

## Monitoring Multi-Agent Systems

Good monitoring is essential:

**Agent Health**: Is each agent functioning? How many errors? Response times?

**Message Flow**: Are messages being delivered? Any bottlenecks?

**Consensus Quality**: When agents disagree, is resolution producing good outcomes?

**Efficiency**: Is specialization actually improving performance or just adding overhead?

## 🎯 Key Takeaways

✅ **Architecture choice** matters: flat, hierarchical, and market-based designs have different tradeoffs

✅ **Specialization** works when coordination benefits exceed overhead

✅ **Communication protocols** enable clear message passing between agents

✅ **Conflict resolution** strategies (voting, authority, debate, compromise) determine how disagreements are handled

✅ **Coordination patterns** (event-driven, goal-driven, contract-based, publish-subscribe) enable different workflows

✅ **Deadlock prevention** requires timeouts, priority schemes, and cycle detection

✅ **Monitoring** tracks agent health, messaging flow, consensus quality, and efficiency
