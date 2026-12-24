# AI Agents Explained for Agentic System Design

**Source**: AI Agents Explained for Agentic System Design.pdf

## 🎯 Key Concepts

1. Identify software, physical, and hybrid agent types, trace the shift from rule-based systems to LLM-
powered agents, and learn when an agent is justified over simpler automation.
2. While early LLM
applications focused on single-turn interactions or basic text generation, the field of AI agents, with its roots in earlier
rule-based and learning-based systems, has seen a significant resurgence and transformation.
3. A new category of
intelligent systems, powered by LLMs, has emerged.
4. These systems are not limited to processing information in
isolation.
5. They are designed to carry out complex, multi-step tasks on behalf of users, often without explicit
instructions at every step.
6. In this course, we’ll move beyond individual agents to focus on agentic system design.
7. This means understanding
how individual agents are not just standalone entities, but are architected and integrated as part of larger, cohesive
systems.
8. Effective agentic system design involves making deliberate architectural choices and utilizing reusable
Ask
patterns to create reliable, scalable, and adaptive AI solutions.
9. Real-world agentic systems often involve multiple
interacting agents, necessitating careful planning, communication, and arbitration as fundamental design aspects.
10. 1/21
AI Agents Explained for Agentic System Design
By the end of this lesson, you will be able to:
Define what makes a system an AI agent.
11. Distinguish between AI models and agents.
12. Identify different types of agents and their roles.

## 📌 Interview Prep Summary

1. The key is that the agent’s actions are grounded in its reasoning process and
3/21
AI Agents Explained for Agentic System Design
tailored to its goals.
2. Continuity Maintains memory or context over time, allowing multi-turn
reasoning.
3. Flexibility Can revise plans and policies when objectives or context change,
provided the agent’s perception, memory, and planning modules
support it.
4. The key difference is this: the agent takes initiative and operates over time, often within a loop of perception,
reasoning, and action.
5. 8/21
AI Agents Explained for Agentic System Design
Software-based AI agent
Examples include:
A chatbot that provides customer service on a retail website.
6. Key characteristics:
No physical sensors or hardware.
7. Ask
Key characteristics:
10/21
AI Agents Explained for Agentic System Design
Sense the physical world using embedded sensors.
8. Key characteristics:
Operate across both digital and physical domains.
9. Adapt and improve through real-world feedback loops, potentially by periodically retraining its perception
module with logged sensor data.
10. As we move from
software-based to hybrid agents, the challenges grow, and so do the opportunities for creating deeply intelligent
systems.
11. While supervised learning models, like CNNs and RNNs, enable advancements in perception for agents (e.
12. It allows agents to
learn complex behaviors through trial and error, receiving rewards for good actions and penalties for bad ones.

## 💡 Examples & Applications

1. While early LLM
applications focused on single-turn interactions or basic text generation, the field of AI agents, with its roots in earlier
rule-based and learning-based systems, has seen a significant resurgence and transformation.
2. They are designed to carry out complex, multi-step tasks on behalf of users, often without explicit
instructions at every step.
3. Evaluate when to use an agent instead of a simpler solution.
4. Unlike a passive model that
requires a user to query it or interpret its outputs, an AI agent is an active entity.
5. This could mean reading text from a user,
analyzing images or audio, or retrieving data from sensors or databases.
6. LLMs like gpt-6-astra, claude-
fable-5-1, and gemini-3.
7. 8-flash are often used here, providing powerful language-based reasoning abilities.
8. Agents can be reactive, responding directly to immediate stimuli, or deliberative, engaging in multi-step planning
and reasoning before acting.
9. This full pipeline, which includes sensing, interpreting, and acting, captures what makes an AI system agentic rather
than reactive.
10. For example:
A classification model predicts whether an email is spam or not.

## 🔗 Related Topics

- Architecture and design patterns
- System implementation strategies
- Performance optimization
- Scalability considerations
- Best practices and guidelines
