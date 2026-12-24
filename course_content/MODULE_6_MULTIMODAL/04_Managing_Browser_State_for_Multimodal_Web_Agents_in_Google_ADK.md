# Managing Browser State for Multimodal Web Agents in Google ADK

**Source**: Managing Browser State for Multimodal Web Agents in Google ADK.pdf

## 🎯 Key Concepts

1. Managing Browser State for Multimodal Web Agents in Google ADK
Home Courses Agentic System Design
Managing the Browser State
Explore how to manage browser state in a multimodal web agent using Google ADK.
2. In the previous lesson, we observed the web agent seamlessly navigating, clicking, and extracting information.
3. If we were to start a new
browser instance for every tool call, the agent would lose its place, its active tabs, and its login cookies.
4. In this lesson, we will
explore src/agent.
5. py to see how the system is launched, and then dive deep into src/tools/browser_runtime.
6. py
to understand how we keep the browser alive and track the agent's history across the ReAct loop.
7. Ask
The entry point: agent.
8. py
1/7
Managing Browser State for Multimodal Web Agents in Google ADK
Before we dive into complex state management, let's look at how the application actually starts.
9. In Google ADK,
agents are typically defined in their own modules and imported into a main entry point.
10. Our entry point is src/agent.
11. web_agent import build_root_agent
5 root_agent = build_root_agent()
The ADK application entry point (src/agent.
12. py)
Line 3: We import the factory function build_root_agent from our agent definition file
(src/adk_agent/web_agent.

## 📌 Interview Prep Summary

1. Understand maintaining Playwright sessions,
tracking element history, and bridging stateless LLM calls with a stateful browser to enable continuous, context-aware web
interactions.
2. However, under the hood, we face a fundamental
architectural challenge: Large Language Models (LLMs) and their function-calling APIs are inherently stateless.
3. To solve this, we must build a bridge between the stateless LLM and a highly stateful browser.
4. Line 14: last_elements is the most important field for multimodal grounding.
5. We achieve this with the start() and ensure_page() methods:
4/7
Managing Browser State for Multimodal Web Agents in Google ADK
Ace 1Ediatsoyrnc def start(self) -> None:
2 if self.
6. 21 async def ensure_page(self) -> Page:
22 if not self.
7. Consistent viewport sizing is crucial for multimodal agents; it ensures the VLM sees a standard desktop
layout and prevents elements from shifting unexpectedly.
8. Lines 19–23: The ensure_page method is a helper wrapper.

## 💡 Examples & Applications

1. From
the user's perspective, it looks like a single continuous session.
2. Every
time the LLM decides to use a tool (like click or type), it sends a standalone API request.
3. We will explore the
implementation of this factory function in Lesson 4.
4. The browser runtime: Keeping the session alive
When the LLM uses a tool like capture_observation(), the browser needs to take a screenshot.
5. 2/7
Managing Browser State for Multimodal Web Agents in Google ADK
To handle this, we use the BrowserRuntime class.
6. Lines 8–9: We use the @dataclass decorator to define the BrowserRuntime class, which stores our
Playwright objects and session memory.
7. Lines 17–18: action_history and visited_urls keep a running log of where the agent has been and which
tools it has used during the session.
8. We use these to detect if the LLM
is stuck in an infinite loop (for example, repeatedly clicking a nonresponsive element) so we can intervene.
9. 6/7
Managing Browser State for Multimodal Web Agents in Google ADK
Why do we do this? In Google ADK (and most LLM framework tool implementations), tools are standard Python
functions.
10. py uses a dataclass and the singleton pattern to
safely maintain Playwright browser state and element history across asynchronous LLM API calls.

## 🔗 Related Topics

- Architecture and design patterns
- System implementation strategies
- Performance optimization
- Scalability considerations
- Best practices and guidelines
