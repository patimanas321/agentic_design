# Design Strategies and Challenges in Agentic AI Systems

**Source**: Design Strategies and Challenges in Agentic AI Systems.pdf

## 🎯 Key Concepts

1. Learn practical strategies such as model selection, caching, human oversight, fault
tolerance, and modular architectures to build resilient, scalable, and trustworthy AI agents for real-world production environments.
2. We’ve now explored the foundational elements of AI agents: their core components, architectural loops, orchestration
patterns, and the crucial role of guardrails and human oversight.
3. As we move from theory to practical system design,
it’s vital to recognize that building robust, production-ready agentic AI systems involves navigating a set of inherent
challenges.
4. These are not merely technical hurdles, but fundamental considerations that will shape our architectural
decisions and directly impact our system’s reliability, cost, performance, and user experience.
5. This lesson consolidates these key challenges and, more importantly, provides practical design strategies for
mitigating them.
6. Understanding these potential pitfalls upfront allows us to proactively build resilience,
trustworthiness, and efficiency into our agentic systems.
7. Ask
High inference latency
1/18
Design Strategies and Challenges in Agentic AI Systems
Large language models (LLMs), especially the more capable ones, are computationally intensive.
8. This can lead to
significant delays in an agent’s response time, often referred to as high inference latency.
9. Complex agentic workflows involving multiple LLM calls,
tool invocations, or multi-agent interactions further exacerbate this.
10. Slow responses frustrate users and can make the agent feel unintelligent or unresponsive.
11. This pattern, often called routing, ensures that you use the right model
for the job, optimizing for both cost and speed.
12. If the agent
repeatedly asks for the same static information, or if a tool call consistently returns the same result for identical
inputs, cache the response to avoid re-running the LLM or tool calls.

## 📌 Interview Prep Summary

1. As we move from theory to practical system design,
it’s vital to recognize that building robust, production-ready agentic AI systems involves navigating a set of inherent
challenges.
2. This lesson consolidates these key challenges and, more importantly, provides practical design strategies for
mitigating them.
3. Understanding these potential pitfalls upfront allows us to proactively build resilience,
trustworthiness, and efficiency into our agentic systems.
4. Ask
High inference latency
1/18
Design Strategies and Challenges in Agentic AI Systems
Large language models (LLMs), especially the more capable ones, are computationally intensive.
5. This challenge is critical in
real-time applications like customer support, financial trading, or interactive tools, where even small delays can
degrade user experience or lead to missed opportunities.
6. This pattern, often called routing, ensures that you use the right model
for the job, optimizing for both cost and speed.
7. This allows the system to continue
Ask
processing other requests without waiting for long-running tasks to complete.
8. Consider edge computing if responsiveness to localized inputs is
3/18
Design Strategies and Challenges in Agentic AI Systems
paramount.
9. The following are some of the design strategies that can help reduce this issue:
Ask
4/18
Design Strategies and Challenges in Agentic AI Systems
Grounding an agent in a verifiable knowledge base can combat hallucination.
10. Confidence scoring: Design agents to provide a confidence score for their responses or recommendations.
11. Clear instructions and prompt engineering: Ensure instructions are precise, define the expected output
format, and explicitly state constraints (e.
12. Designing sophisticated memory systems involves trade-offs between storage cost,
5/18
Design Strategies and Challenges in Agentic AI Systems
retrieval latency, and the complexity of managing consistency across distributed components.

## 💡 Examples & Applications

1. Learn practical strategies such as model selection, caching, human oversight, fault
tolerance, and modular architectures to build resilient, scalable, and trustworthy AI agents for real-world production environments.
2. These are not merely technical hurdles, but fundamental considerations that will shape our architectural
decisions and directly impact our system’s reliability, cost, performance, and user experience.
3. This challenge is critical in
real-time applications like customer support, financial trading, or interactive tools, where even small delays can
degrade user experience or lead to missed opportunities.
4. Slow responses frustrate users and can make the agent feel unintelligent or unresponsive.
5. This pattern, often called routing, ensures that you use the right model
for the job, optimizing for both cost and speed.
6. Model optimization: Employ techniques like quantization, pruning, and knowledge distillation to reduce the
model’s size and computational requirements without significant loss of accuracy.
7. Caching mechanisms: Implement caching for frequently requested or deterministic outputs.
8. For example, if an agent needs to check multiple data
sources for information before making a decision, trigger all necessary API calls in parallel.
9. Asynchronous processing: For tasks that don’t require immediate user response (e.
10. ” This inherent uncertainty is a significant concern, especially in high-stakes applications like medical
diagnosis, legal analysis, or financial advice, where incorrect outputs can have severe consequences.

## 🔗 Related Topics

- Architecture and design patterns
- System implementation strategies
- Performance optimization
- Scalability considerations
- Best practices and guidelines
