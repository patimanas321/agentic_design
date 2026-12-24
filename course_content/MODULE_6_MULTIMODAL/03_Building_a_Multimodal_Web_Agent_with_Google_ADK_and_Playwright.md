# Building a Multimodal Web Agent with Google ADK and Playwright

**Source**: Building a Multimodal Web Agent with Google ADK and Playwright.pdf

## 🎯 Key Concepts

1. Building a Multimodal Web Agent with Google ADK and Playwright
Home Courses Agentic System Design
From Design to a Running Multimodal Web Agent
Explore the transition from designing to running a multimodal web agent using Google ADK.
2. Understand how the agent observes,
acts, and navigates real websites, inspect project structure, and verify the agent's behavior by analyzing run artifacts and logs.
3. In the previous chapter, we designed the architecture of a multimodal web agent: how it observes pages, chooses
actions, and stays grounded while interacting with the web.
4. But architecture diagrams alone are not enough.
5. To
understand whether a design actually works, we need to study the implementation, run the agent on real websites,
and inspect what happens step by step.
6. This lesson is the starting point for that transition from design to code.
7. Before diving into individual functions and
components, we will build a practical mental map of the project.
8. You will watch the agent perform a real task, explore
the main folders and files in the repository, and learn which outputs to inspect after a run for debugging and
verification.
9. 1/10
Building a Multimodal Web Agent with Google ADK and Playwright
List the files you would open after a run to replay what happened.
10. Output
Ask
2/10
Building a Multimodal Web Agent with Google ADK and Playwright
Ask
Screen recording of the multimodal web agent running the LinkedIn task in the ADK web UI.
11. Watch for alternating observations (screenshots and
labeled elements) and single-step actions
3/10
Building a Multimodal Web Agent with Google ADK and Playwright
Note: Your environment may show different URLs or extra steps.
12. Observations: After meaningful navigation or actions, the system refreshes what the model can see: a viewport
capture, overlays that assign numeric labels to candidate interactive regions, and text summaries of those
regions.

## 📌 Interview Prep Summary

1. When multimodal fusion is enabled, you may also see a visual-language summary layered on top of the
DOM-based view.
2. Friction you might see: Search engines sometimes show challenge or rate-limit pages.
3. Stopping: When the task is considered complete, you should hear or see a final answer that includes the
requested content (post text and URL) when the site allows public access.
4. If a provider
responds with a challenge page, you might see recovery behavior instead of immediate results.

## 💡 Examples & Applications

1. To
understand whether a design actually works, we need to study the implementation, run the agent on real websites,
and inspect what happens step by step.
2. By the end of this lesson, you should be able to:
Ask
Describe, at a high level, what happens during a demo run: observations, tool use, and final response.
3. Task prompt used for the demo: Go to LinkedIn, find the company "Google," and tell me the most recent post
they made.
4. Decisions and actions: The model proposes steps such as opening a search, typing a query, clicking a result,
dismissing a banner, scrolling the feed, or submitting a final answer.
5. A good run either recovers (for example, by trying another path) or stops
with an honest limitation.
6. Both outcomes are useful for learning.
7. Stopping: When the task is considered complete, you should hear or see a final answer that includes the
requested content (post text and URL) when the site allows public access.
8. Project structure
To implement this workflow, our codebase is broken down into specific, modular responsibilities.
9. When we run the agent, the implementation automatically writes files
under an artifacts folder next to our working directory.

## 🔗 Related Topics

- Architecture and design patterns
- System implementation strategies
- Performance optimization
- Scalability considerations
- Best practices and guidelines
