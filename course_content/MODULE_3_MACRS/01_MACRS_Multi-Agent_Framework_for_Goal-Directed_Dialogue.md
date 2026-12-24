# MACRS Multi-Agent Framework for Goal-Directed Dialogue

**Source**: MACRS Multi-Agent Framework for Goal-Directed Dialogue.pdf

## 🎯 Key Concepts

1. In the previous lesson, we saw how MACRS reimagines conversational recommendation as a multi-agent system,
where different agents bring specialized capabilities to the table.
2. But here’s a key challenge: even with well-designed
agents, who decides what actually gets said?
Imagine this everyday moment: you’re chatting with a recommendation assistant about what to watch tonight.
3. In goal-directed dialogue, the system isn’t just filling time; it’s trying to accomplish
something.
4. That means every turn should be: Ask
Purposeful
Context-aware
1/11
MACRS Multi-Agent Framework for Goal-Directed Dialogue
Strategically chosen
Many LLM-based chat systems fall short here.
5. Generate options using specialized responder agents.
6. Select the best one using a central planner agent.
7. Each agent proposes what it thinks the system should say next, based on its
specific goal and knowledge.
8. But how do they know what to say?
3/11
MACRS Multi-Agent Framework for Goal-Directed Dialogue
That’s where profiling instructions come in.
9. Each responder agent is primed with role-specific instructions (provided through prompts) and has access to:
Dialogue history: To avoid repetition or irrelevance.
10. Agent goal: Whether it is meant to ask a question, recommend an item, or keep the conversation light and
engaging.
11. These role-specific instructions are critical examples of prompt design for specialized agents.
12. For instance, the
MACRS paper specifies prompts like:
Asking agent: “You should elicit user preferences by asking questions.

## 📌 Interview Prep Summary

1. Learn how goal-directed dialogue benefits from coordinated
decision-making, shared memory, and strategic oversight to deliver coherent and purposeful recommendations.
2. But here’s a key challenge: even with well-designed
agents, who decides what actually gets said?
Imagine this everyday moment: you’re chatting with a recommendation assistant about what to watch tonight.
3. Each responder agent is primed with role-specific instructions (provided through prompts) and has access to:
Dialogue history: To avoid repetition or irrelevance.
4. This is to ensure robust and predictable behavior in diverse scenarios.
5. This allows it to reason not just over surface features like keywords, but also semantic relevance, dialogue strategy,
and conversational timing.
6. This mirrors how human teams work, task division leads to improved focus, clearer
logic, and easier debugging.
7. Maintain shared memory: By giving all agents access to a common user profile and dialogue history, MACRS
ensures coherence.
8. Trade-offs of multi-agent orchestration (latency and cost): While MACRS’s multi-agent architecture offers
significant advantages in dialogue control and adaptability, it’s important for system designers to recognize a
practical trade-off.
9. However, this overhead is often justified by the enhanced performance in goal-
directed dialogue, and improved interpretability.

## 💡 Examples & Applications

1. One
moment, it asks if you like thrillers.
2. It’s not about what can be said, but about what should be said next to move
the conversation forward.
3. Ask
Think of it like a brainstorming session.
4. User profile: What the user has already revealed, liked, skipped, or responded to.
5. These role-specific instructions are critical examples of prompt design for specialized agents.
6. For instance, the
MACRS paper specifies prompts like:
Asking agent: “You should elicit user preferences by asking questions.
7. ”
Chit-chat agent: “You should chit-chat with the user to learn about their preferences.
8. You can express your
admiration for certain item elements to guide the conversation towards them, thereby gaining insights into the
user preferences regarding those elements.
9. ”
Recommending agent: “You should recommend an item to user, and generate an engaging description about
the item.
10. ”
Similarly, the planner agent receives an instruction like:
Planner agent: “Choose one of the candidate responses based on three different dialogue acts.

## 🔗 Related Topics

- Architecture and design patterns
- System implementation strategies
- Performance optimization
- Scalability considerations
- Best practices and guidelines
