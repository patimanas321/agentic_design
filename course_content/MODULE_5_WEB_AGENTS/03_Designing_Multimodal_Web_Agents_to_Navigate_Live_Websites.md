# Designing Multimodal Web Agents to Navigate Live Websites

**Source**: Designing Multimodal Web Agents to Navigate Live Websites.pdf

## 🎯 Key Concepts

1. Problem space: Multimodal web agents
So far in this course, we’ve seen agents designed for specific, relatively contained environments.
2. Now, we’re going to
explore a new and incredibly complex environment for agents to operate in: the live web.
3. What is a web agent?
A web agent is an autonomous system designed to navigate and interact with real-world websites to complete tasks
on behalf of a user.
4. Unlike a simple web scraper that just extracts data, a true web agent can perform actions like a
Ask
human: clicking buttons, typing in forms, and making decisions based on what it sees.
5. The foundational tool: HTML
To perform any action, an agent must first understand the structure of a webpage.
6. For an agent, it’s an incredibly valuable source of signals because it explicitly
defines the interactive elements on a page.
7. By parsing the HTML, an agent can perform a number of functions
outlined below.
8. 2/9
Designing Multimodal Web Agents to Navigate Live Websites
Understand element types: It knows the difference between a clickable <button> and a fillable <input
type="text">.
9. For early web agents, HTML was the only way they could perceive their environment.
10. The limitations of an HTML-only approach
While HTML provides the raw structure, it has serious drawbacks when used as the sole source of information for a
web agent.
11. It lacks visual context: The way a website looks, its layout, colors, and design, provides a huge amount of
information that is completely lost in the raw code.
12. An agent that
only reads HTML is essentially unaware of the final, rendered user experience.

## 📌 Interview Prep Summary

1. The limitations of an HTML-only approach
While HTML provides the raw structure, it has serious drawbacks when used as the sole source of information for a
web agent.
2. It’s verbose and noisy: Modern HTML is often massive and filled with complex code for styling and scripts,
making it difficult for an LLM to find the important signals.
3. It lacks visual context: The way a website looks, its layout, colors, and design, provides a huge amount of
information that is completely lost in the raw code.
4. Important context from images is also missing.
5. It allows the agent to understand visual cues, layout, and the context of images, which are critical for effective
navigation.
6. This multimodal approach is incredibly promising, but it also introduces a new and fundamental challenge.
7. Ask
The core challenge: The grounding problem
4/9
Designing Multimodal Web Agents to Navigate Live Websites
The ability for an agent to “see“ a webpage is a major leap forward.
8. However, it also creates a fundamental challenge
that we, as agent designers, must solve, and that is the grounding problem.
9. 5/9
Designing Multimodal Web Agents to Navigate Live Websites
This is precisely the challenge a multimodal web agent faces.
10. Solving this grounding problem is the key to unlocking the full potential of multimodal web agents.

## 💡 Examples & Applications

1. What is a web agent?
A web agent is an autonomous system designed to navigate and interact with real-world websites to complete tasks
on behalf of a user.
2. Unlike a simple web scraper that just extracts data, a true web agent can perform actions like a
Ask
human: clicking buttons, typing in forms, and making decisions based on what it sees.
3. For an agent, it’s an incredibly valuable source of signals because it explicitly
defines the interactive elements on a page.
4. The limitations of an HTML-only approach
While HTML provides the raw structure, it has serious drawbacks when used as the sole source of information for a
web agent.
5. An agent that
only reads HTML is essentially unaware of the final, rendered user experience.
6. Because of these issues, text-only web agents often struggle to navigate complex, modern websites.
7. Ask
The rise of multimodal agents
3/9
Designing Multimodal Web Agents to Navigate Live Websites
The recent development of Large Multimodal Models (LMMs) like GPT-4V has opened up a brand new, more human-
like approach to web agents.
8. This visual understanding is a game-changer because:
It’s more intuitive and information-dense, much closer to how humans browse.
9. Let’s use a new analogy of a busy restaurant kitchen.
10. This means correctly identifying:
Which pan to use.

## 🔗 Related Topics

- Architecture and design patterns
- System implementation strategies
- Performance optimization
- Scalability considerations
- Best practices and guidelines
