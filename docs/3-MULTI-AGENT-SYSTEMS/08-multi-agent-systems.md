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

---```python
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
from autogen import ConversableAgent, GroupChat, GroupChatManager
import time
import uuid

# MAF agents maintain conversation history automatically through chat_messages
class MultiAgentSystem:
    def __init__(self):
        # Create agents - each maintains its own chat_messages
        self.manager = AssistantAgent(
            name="Manager",
            llm_config={"model": "gpt-4", "api_key": "YOUR_API_KEY"},
            system_message="You manage and delegate tasks to specialist agents."
        )
        
        self.technical_agent = AssistantAgent(
            name="TechnicalSpecialist",
            llm_config={"model": "gpt-4", "api_key": "YOUR_API_KEY"},
            system_message="You handle technical issues."
        )
        
        self.billing_agent = AssistantAgent(
            name="BillingSpecialist",
            llm_config={"model": "gpt-4", "api_key": "YOUR_API_KEY"},
            system_message="You handle billing and account issues."
        )
    
    def handle_customer_request(self, request):
        # Create GroupChat for multi-agent coordination
        groupchat = GroupChat(
            agents=[self.manager, self.technical_agent, self.billing_agent],
            messages=[],
            max_round=5,
        )
        
        manager = GroupChatManager(groupchat=groupchat, llm_config={"model": "gpt-4"})
        
        # Manager initiates conversation - all agents' chat_messages are updated
        self.manager.initiate_chat(manager, message=f"Customer request: {request}")
        
        # Access conversation history from any agent's chat_messages
        return self.manager.chat_messages

# Hierarchical coordination in MAF
def handle_hierarchical_request(request):
    manager = AssistantAgent(name="Manager", llm_config={"model": "gpt-4"})
    specialist = AssistantAgent(name="Specialist", llm_config={"model": "gpt-4"})
    
    user = UserProxyAgent(name="user", human_input_mode="NEVER")
    
    # Manager handles initial routing
    user.initiate_chat(manager, message=request)
    
    # Manager's chat_messages show its reasoning
    return manager.chat_messages
```

## Conflict Resolution

When agents disagree, how do you resolve it?

**Voting**: Each agent gets a vote. Majority rules. Fair but can suppress minority insights.

**Authority-based**: One agent (manager or domain expert) decides. Clear but potentially wrong if that agent is mistaken.

**Debate**: Agents argue their position and try to convince others. The most persuasive argument wins. Transparent but time-consuming.

**Compromise**: Find middle ground. If one agent says "this will cost $1M" and another says "$2M", maybe $1.5M is the estimate. Reasonable but can combine bad estimates.

```python
from autogen import AssistantAgent, ConversableAgent

# Conflict resolution using MAF agents
# Agents argue their position and reach consensus through GroupChat

def resolve_conflict_through_debate():
    # Create debater agents
    optimistic_agent = AssistantAgent(
        name="Optimist",
        llm_config={"model": "gpt-4", "api_key": "YOUR_API_KEY"},
        system_message="You are optimistic about project timelines. Argue why tasks will finish quickly."
    )
    
    pessimistic_agent = AssistantAgent(
        name="Pessimist",
        llm_config={"model": "gpt-4", "api_key": "YOUR_API_KEY"},
        system_message="You are cautious about estimates. Argue why timelines need buffers."
    )
    
    moderator = AssistantAgent(
        name="Moderator",
        llm_config={"model": "gpt-4", "api_key": "YOUR_API_KEY"},
        system_message="You facilitate debate and reach reasonable consensus."
    )
    
    # Use GroupChat for structured debate
    groupchat = GroupChat(
        agents=[optimistic_agent, pessimistic_agent, moderator],
        messages=[],
        max_round=4,
    )
    
    manager = GroupChatManager(groupchat=groupchat, llm_config={"model": "gpt-4"})
    
    # Start debate - all agents' chat_messages track the discussion
    optimistic_agent.initiate_chat(
        manager, 
        message="Project timeline estimate: We can complete the API in 2 weeks"
    )
    
    # Extract consensus from moderator's chat_messages
    consensus = moderator.chat_messages[-1] if moderator.chat_messages else None
    return consensus
```

## Coordination Patterns

**Event-driven**: Agents react to events. When X happens, agents interested in X respond.

**Goal-driven**: Agents work toward shared goals. The system defines global objectives and agents coordinate to achieve them.

**Contract-based**: Agents make contracts with each other. "If you do X, I'll do Y."

**Publish-subscribe**: Agents publish information, others subscribe to what interests them.

```python
from autogen import AssistantAgent, GroupChat, GroupChatManager

# Publish-Subscribe coordination with MAF
# Agents in GroupChat automatically receive all messages in chat_messages

def setup_publish_subscribe_system():
    # Create agents that subscribe to different topics
    subscriber_analytics = AssistantAgent(
        name="Analytics",
        llm_config={"model": "gpt-4", "api_key": "YOUR_API_KEY"},
        system_message="You process analytics events and reports insights."
    )
    
    subscriber_alerts = AssistantAgent(
        name="AlertSystem",
        llm_config={"model": "gpt-4", "api_key": "YOUR_API_KEY"},
        system_message="You monitor alerts and escalate critical issues."
    )
    
    publisher = AssistantAgent(
        name="EventPublisher",
        llm_config={"model": "gpt-4", "api_key": "YOUR_API_KEY"},
        system_message="You publish system events that all subscribers receive."
    )
    
    # GroupChat provides automatic publish-subscribe
    # All agents receive all messages in their chat_messages
    groupchat = GroupChat(
        agents=[publisher, subscriber_analytics, subscriber_alerts],
        messages=[],
        max_round=6,
    )
    
    manager = GroupChatManager(groupchat=groupchat, llm_config={"model": "gpt-4"})
    
    # Publish event - both subscribers automatically receive it
    publisher.initiate_chat(
        manager,
        message="New event: User signup rate increased 50%. Database CPU at 85%."
    )
    
    # All subscribers' chat_messages contain the event
    return subscriber_analytics.chat_messages, subscriber_alerts.chat_messages
```

## Deadlock and Livelock Prevention

Multi-agent systems can get stuck:

**Deadlock**: Agent A waits for Agent B, who waits for Agent C, who waits for Agent A. Nothing happens.

**Livelock**: Agents keep responding to each other without making progress.

Solutions include timeouts, priority schemes, and deadlock detection.

```python
from autogen import ConversableAgent, AssistantAgent, UserProxyAgent

# Deadlock prevention in MAF
# MAF handles message passing with automatic timeouts and recovery

def prevent_deadlock_with_maf():
    # Create agents with built-in timeout handling
    agent_a = AssistantAgent(
        name="AgentA",
        llm_config={"model": "gpt-4", "api_key": "YOUR_API_KEY"},
    )
    
    agent_b = AssistantAgent(
        name="AgentB",
        llm_config={"model": "gpt-4", "api_key": "YOUR_API_KEY"},
    )
    
    # Use GroupChat for safe coordination
    # MAF prevents deadlock through:
    # 1. max_round limit
    # 2. Automatic message timeout handling
    # 3. Clear communication protocol
    
    groupchat = GroupChat(
        agents=[agent_a, agent_b],
        messages=[],
        max_round=10,  # Prevents infinite loops
    )
    
    manager = GroupChatManager(
        groupchat=groupchat,
        llm_config={"model": "gpt-4"}
    )
    
    # Communication with built-in deadlock protection
    agent_a.initiate_chat(
        manager,
        message="Let's coordinate: I need response from B to proceed"
    )
    
    # chat_messages shows successful communication without deadlock
    return agent_a.chat_messages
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
