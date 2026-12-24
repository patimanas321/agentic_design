# Building Trustworthy AI Agents with Guardrails and Human Oversight

**Source**: Building Trustworthy AI Agents with Guardrails and Human Oversight.pdf

## 🎯 Key Concepts

1. Understand different types of safeguards, best practices, and trade-offs for balancing safety with agent
utility.
2. This lesson teaches you to design agents that are both autonomous and responsible, with layered protections ensuring safe
and transparent operation in complex environments.
3. When we build agents that can take action in the world, not just answer questions, trust becomes a design
requirement rather than a nice-to-have.
4. It’s
another for an agent to cancel a user’s subscription, send money to the wrong account, or expose private data.
5. As
agents gain more autonomy, we also take on greater responsibility for their behavior.
6. In this lesson, we’ll explore how to make agents safer, more predictable, and easier to monitor.
7. We’ll start with
guardrails, which are systems designed to catch risky behavior before it causes harm.
8. Ask
Building trustworthy agents does not mean giving up flexibility.
9. It means designing for safety while maintaining utility,
so agents can be both helpful and responsible.
10. 1/22
Building Trustworthy AI Agents with Guardrails and Human Oversight
By the end of this lesson, you will be able to:
Explain why trust and safety are essential in agentic systems.
11. Apply best practices for designing guardrails that balance safety with flexibility.
12. Recognize when and where human oversight is necessary in agent workflows.

## 📌 Interview Prep Summary

1. They do not tell the agent how to solve a
problem; instead, they help ensure the solution stays within safe, expected limits.
2. Guardrails are implemented as distinct modules that intercept data at key
points in the agentic loop:
Input guardrails: Applied before the LLM receives an input (e.
3. Ask
2/22
Building Trustworthy AI Agents with Guardrails and Human Oversight
They are especially important in agentic systems because agents do more than generate responses.
4. A
more critical concern is when an agent generates information that is not supported by the provided context, leading
to hallucinations.
5. Contextual grounding checks help ensure that an agent’s actions or outputs remain focused on the
user’s intent, and are factually supported by its knowledge sources.
6. For example, if an agent is asked to summarize a
document but instead generates commentary, or provides information not present in the document, that’s a relevance
or grounding failure.
7. Add prompt constraints that remind the model to stay on topic and only use provided context.
8. This type of guardrail is especially important in agents that work with long documents, open-ended queries, or
search-driven workflows.
9. ,Ask
content processors) to ensure that the system stays aligned with organizational values and ethical standards.
10. A guardrail should
ensure that only data tied to the current user or session is retrieved, and any identifiers (like full names or IDs) are
masked in the response unless explicitly authorized.
11. The following are the ways to implement tool use safeguards:
Allowlisting: Explicitly define which tools an agent is allowed to use in a given context or role.
12. Argument validation: Ensure that inputs to tools meet strict criteria before the tool is invoked.

## 💡 Examples & Applications

1. It’s
another for an agent to cancel a user’s subscription, send money to the wrong account, or expose private data.
2. We’ll start with
guardrails, which are systems designed to catch risky behavior before it causes harm.
3. It means designing for safety while maintaining utility,
so agents can be both helpful and responsible.
4. Apply best practices for designing guardrails that balance safety with flexibility.
5. In practice, this means checking
inputs and outputs, filtering unsafe content, and placing constraints on tool use or API calls.
6. Guardrails are implemented as distinct modules that intercept data at key
points in the agentic loop:
Input guardrails: Applied before the LLM receives an input (e.
7. , user query, sensor data).
8. Tool-use guardrails: Applied before a tool is executed.
9. Ask
2/22
Building Trustworthy AI Agents with Guardrails and Human Oversight
They are especially important in agentic systems because agents do more than generate responses.
10. Guardrails help us catch the moments when those actions might go wrong, violate policy, or put users at risk.

## 🔗 Related Topics

- Architecture and design patterns
- System implementation strategies
- Performance optimization
- Scalability considerations
- Best practices and guidelines
