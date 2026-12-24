# Module 3.2: Multi-Agent Systems Design

## Scaling Beyond Single Agents

As problems become more complex, single agents hit limits. A customer service agent might need specialists: one for technical issues, one for billing, one for account management. Rather than trying to make one agent handle everything, multi-agent systems divide labor and coordinate.

The key insight is that **coordination overhead is worth paying when specialization benefits exceed the cost of coordination**.

## Multi-Agent System Architectures

**Flat Architecture**: All agents are peers with no hierarchy. They communicate directly and negotiate outcomes.

Advantages: No bottleneck, flexible, resilient (if one agent fails, others continue).
Disadvantages: Coordination is complex, conflicts are hard to resolve, difficult to ensure global coherence.

**Hierarchical Architecture**: A manager or coordinator agent directs other agents.

Advantages: Clear authority, easier to maintain global constraints, easier to debug (decisions have clear accountability).
Disadvantages: Manager becomes a bottleneck, if manager fails the whole system fails, less flexibility.

**Market-based Architecture**: Agents act as buyers and sellers of services. Problems are auctioned to the agent best suited to solve them.

Advantages: Natural load balancing, agents self-organize, inherently scalable.
Disadvantages: Price calculation is non-trivial, might not find optimal solutions, overhead of running "auctions".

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
class Message:
    def __init__(self, sender_id, recipient_id, message_type, content):
        self.sender_id = sender_id
        self.recipient_id = recipient_id
        self.message_type = message_type
        self.content = content
        self.timestamp = time.time()
        self.id = str(uuid.uuid4())
    
    def __str__(self):
        return f"Message({self.message_type}) from {self.sender_id} to {self.recipient_id}"

class MessageBus:
    def __init__(self):
        self.pending_messages = {}
        self.delivered_messages = {}
    
    def send_message(self, message, timeout=5):
        """Send message and optionally wait for response"""
        self.pending_messages[message.id] = message
        
        # Deliver message
        recipient = self.get_agent(message.recipient_id)
        recipient.receive_message(message)
        
        # Wait for response
        start_time = time.time()
        while time.time() - start_time < timeout:
            if message.id in self.delivered_messages:
                response = self.delivered_messages.pop(message.id)
                return response
            time.sleep(0.1)
        
        # Timeout
        return None
    
    def respond_to_message(self, original_message_id, response):
        """Send response to a message"""
        self.delivered_messages[original_message_id] = response
```

## Conflict Resolution

When agents disagree, how do you resolve it?

**Voting**: Each agent gets a vote. Majority rules. Fair but can suppress minority insights.

**Authority-based**: One agent (manager or domain expert) decides. Clear but potentially wrong if that agent is mistaken.

**Debate**: Agents argue their position and try to convince others. The most persuasive argument wins. Transparent but time-consuming.

**Compromise**: Find middle ground. If one agent says "this will cost $1M" and another says "$2M", maybe $1.5M is the estimate. Reasonable but can combine bad estimates.

```python
class ConflictResolver:
    def __init__(self, resolution_strategy='voting'):
        self.strategy = resolution_strategy
    
    def resolve(self, conflicting_positions):
        """Given multiple positions, return consensus"""
        
        if self.strategy == 'voting':
            return self._voting_resolution(conflicting_positions)
        
        elif self.strategy == 'authority':
            # Authority agent decides
            authority_agent = conflicting_positions[0]['agent']  # First is authority
            return conflicting_positions[0]['position']
        
        elif self.strategy == 'debate':
            return self._debate_resolution(conflicting_positions)
        
        elif self.strategy == 'compromise':
            return self._compromise_resolution(conflicting_positions)
    
    def _voting_resolution(self, positions):
        votes = {}
        for pos in positions:
            key = str(pos['position'])
            votes[key] = votes.get(key, 0) + 1
        
        winner = max(votes, key=votes.get)
        return eval(winner) if winner.startswith('[') else winner
    
    def _debate_resolution(self, positions):
        # Each agent makes its case
        arguments = []
        for pos in positions:
            arg = pos['agent'].make_argument(pos['position'])
            arguments.append((pos, arg))
        
        # Judge picks strongest argument
        strongest = max(arguments, key=lambda x: score_argument(x[1]))
        return strongest[0]['position']
```

## Coordination Patterns

**Event-driven**: Agents react to events. When X happens, agents interested in X respond.

**Goal-driven**: Agents work toward shared goals. The system defines global objectives and agents coordinate to achieve them.

**Contract-based**: Agents make contracts with each other. "If you do X, I'll do Y."

**Publish-subscribe**: Agents publish information, others subscribe to what interests them.

```python
class PublishSubscribeCoordination:
    def __init__(self):
        self.subscribers = {}  # topic -> [agent_ids]
        self.message_bus = MessageBus()
    
    def subscribe(self, agent_id, topic):
        """Agent subscribes to a topic"""
        if topic not in self.subscribers:
            self.subscribers[topic] = []
        self.subscribers[topic].append(agent_id)
    
    def publish(self, topic, message):
        """Publish to all subscribers"""
        if topic in self.subscribers:
            for agent_id in self.subscribers[topic]:
                self.message_bus.send_message(
                    Message(
                        sender_id="system",
                        recipient_id=agent_id,
                        message_type="publish",
                        content=message
                    )
                )
```

## Deadlock and Livelock Prevention

Multi-agent systems can get stuck:

**Deadlock**: Agent A waits for Agent B, who waits for Agent C, who waits for Agent A. Nothing happens.

**Livelock**: Agents keep responding to each other without making progress.

Solutions include timeouts, priority schemes, and deadlock detection.

```python
class DeadlockPrevention:
    def __init__(self):
        self.waiting_graph = {}  # who's waiting for whom
        self.timeout = 30  # seconds
    
    def wait_for_response(self, waiting_agent_id, holding_agent_id):
        """Record that waiting_agent waits for holding_agent"""
        self.waiting_graph[waiting_agent_id] = holding_agent_id
        
        # Check for cycles
        if self.has_cycle(waiting_agent_id):
            # Potential deadlock
            self.resolve_deadlock(waiting_agent_id)
            return False
        
        return True
    
    def has_cycle(self, start_agent_id):
        """Detect if there's a wait cycle"""
        visited = set()
        current = start_agent_id
        
        while current and current not in visited:
            visited.add(current)
            current = self.waiting_graph.get(current)
        
        return current is not None
    
    def resolve_deadlock(self, agent_id):
        """Break deadlock by releasing one agent"""
        # Could use priority, random selection, or escalation
        self.message_bus.send_message(
            Message("system", agent_id, "release", {})
        )
```

## Monitoring Multi-Agent Systems

Good monitoring is essential:

**Agent Health**: Is each agent functioning? How many errors? Response times?

**Message Flow**: Are messages being delivered? Any bottlenecks?

**Consensus Quality**: When agents disagree, is resolution producing good outcomes?

**Efficiency**: Is specialization actually improving performance or just adding overhead?

## Key Takeaways

- Choose architecture (flat, hierarchical, market-based) based on problem characteristics
- Specialization works when coordination overhead is worth the benefits
- Clear communication protocols and standardized messages enable agent coordination
- Conflict resolution strategies vary: voting, authority, debate, compromise
- Coordination patterns (event-driven, goal-driven, contract-based, publish-subscribe) enable different workflows
- Prevent deadlock and livelock through timeouts, priority, and detection
- Monitor health, messaging, consensus, and efficiency of multi-agent systems

## See Also

- Module 1.4: Orchestration Patterns - Single-agent orchestration
- Module 3.1: MACRS Framework - Specific multi-agent approach
- Module 3.3: Feedback and Reflection - Improvement mechanisms
