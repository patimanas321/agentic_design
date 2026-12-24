# Building Multimodal Web Agents with Google ADK

**Source**: Building Multimodal Web Agents with Google ADK.pdf

## 🎯 Key Concepts

1. Building Multimodal Web Agents with Google ADK
Mini Map AI Features
Home Courses Agentic System Design
Assembling the Web Agent with Google ADK
Explore how to build a multimodal web agent leveraging the Google Agent Development Kit.
2. Understand the architecture and
orchestration of strict, single-agent, and multi-agent modes while integrating visual grounding and continuous interaction loops.
3. This lesson guides you through assembling the core web agent, managing toolsets, and handling agent workflows for reliable and
adaptive web navigation.
4. However,
tools alone cannot complete a task; they require an intelligent agent to orchestrate them.
5. In this final lesson, we dissect src/adk_agent/web_agent.
6. It resolves the LLM model, handles API versioning differences, and uses a factory function to build the
root agent based on your environment configuration.
7. Because agentic web systems are complex, web_agent.
8. py is
designed to support three distinct operational modes:
1.
9. Strict mode: A heavily constrained, single-agent loop optimized for precise one-to-seven numeric action
commands.
10. Single-agent mode: A WebVoyager-style single agent that uses conversational tool calling.
11. 1/16
Building Multimodal Web Agents with Google ADK
3.
12. Multi-agent workflow: A delegated hierarchy in which a Coordinator manages a Planner, a Vision agent, and a
Browser agent.

## 📌 Interview Prep Summary

1. It resolves the LLM model, handles API versioning differences, and uses a factory function to build the
root agent based on your environment configuration.
2. It conditionally
adds tools and sub_agents only if they are provided, which keeps instantiation clean.
3. Lines 77–88: _resolve_llm_model dynamically assigns the language model.
4. """ Ask
3 load_dotenv()
5 model_name = _resolve_llm_model()
6 strict_mode = os.
5. Multiple scrolls are allowed to browse the webpage.
6. env configuration, resolve the model string, and check whether ADK_STRICT_MODE is
enabled.
7. Lines 33–45: We establish 12 "key guidelines.
8. Lines 60–81: We provide three extensive few-shot examples (E-commerce, Travel, and General Information).
9. Ace 1Edi#t oIrf enabled, run as a single agent with tools (no agent transfer).
10. 2 # This avoids provider/tool-schema validation issues around transfer_to_agent
3 # and is the most reliable mode for demos.
11. py )
Line 4: We check whether ADK_SINGLE_AGENT_MODE is enabled (it defaults to "true" if missing).
12. This ensures that the model explicitly reasons about its next move before executing a tool.

## 💡 Examples & Applications

1. It resolves the LLM model, handles API versioning differences, and uses a factory function to build the
root agent based on your environment configuration.
2. Because agentic web systems are complex, web_agent.
3. Single-agent mode: A WebVoyager-style single agent that uses conversational tool calling.
4. Lines 57–74: _create_workflow_agent prepares arguments specifically for workflow agents, such as loops.
5. When it executes, it first checks whether the
user wants to run the system in "Strict Mode.
6. "
11 "Imagine you are a robot browsing the web, just like humans.
7. Typically used to wait for unfinished webpage processes, with a duration of 5 seco
22 "5.
8. " These rules prevent common LLM pitfalls, such as typing into
buttons (Rule 2), repeating actions when stuck (Rule 4), or navigating away via low-signal global links like
Learning or Feeds (Rule 12).
9. Lines 60–81: We provide three extensive few-shot examples (E-commerce, Travel, and General Information).
10. Step-by-step patterns help the model sequence its tool calls correctly, such as demonstrating that it must
always observe after navigating.

## 🔗 Related Topics

- Architecture and design patterns
- System implementation strategies
- Performance optimization
- Scalability considerations
- Best practices and guidelines
