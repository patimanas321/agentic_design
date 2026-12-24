# Comparing Text-Only and Multimodal Web Agents for Real Tasks

**Source**: Comparing Text-Only and Multimodal Web Agents for Real Tasks.pdf

## 🎯 Key Concepts

1. Comparing Text-Only and Multimodal Web Agents for Real Tasks
Mini Map AI Features
Home Courses Agentic System Design
Text vs.
2. Multimodal Web Agents in a Real-World Task
Learn to evaluate the key differences between text-only and multimodal web agents by examining their approach to booking a flight.
3. Understand how multimodal perception enables agents to interpret and act on visual and textual cues from web pages, leading to
more accurate and reliable task completion compared to text-only agents.
4. We will compare two agent workflows, one text-only and one multimodal, as they attempt the same real-world task:
booking a flight.
5. This detailed walkthrough will highlight the common failure points of text-only agents and show how
a multimodal approach, like WebVoyager’s, is designed to overcome them.
6. A live web task: Book a flight
To truly understand the difference between a text-only web agent and a multimodal one, we need to see them in
action.
7. We’ll give both agents the same, seemingly simple task.
8. ”
Ask
1/12
Comparing Text-Only and Multimodal Web Agents for Real Tasks
The starting point for the flight booking task.
9. For the agents, this page represents a visually simple but structurally complex challenge.
10. For this challenge, we will assume both agents start on the Google Flights homepage.
11. This will give us, as agent designers, a
clear mental model of their strengths and weaknesses.
12. Ask
How a text-only web agent performs the task
2/12
Comparing Text-Only and Multimodal Web Agents for Real Tasks
The tradition text-only web agent agent relies solely on the website’s HTML code to understand and navigate the
page.

## 📌 Interview Prep Summary

1. Multimodal Web Agents in a Real-World Task
Learn to evaluate the key differences between text-only and multimodal web agents by examining their approach to booking a flight.
2. Understand how multimodal perception enables agents to interpret and act on visual and textual cues from web pages, leading to
more accurate and reliable task completion compared to text-only agents.
3. For the agents, this page represents a visually simple but structurally complex challenge.
4. For this challenge, we will assume both agents start on the Google Flights homepage.
5. Without visual context, grounding an action to the correct, visible
element is a significant challenge Ask
We’ll walk through the process of how a text‑only web agent works, step-by-step.
6. 3/12
Comparing Text-Only and Multimodal Web Agents for Real Tasks
Step 1: Analyzing the homepage
Perception (The agent’s view): The agent’s browsing environment provides it with the complete HTML of the
Google Flights homepage.
7. Reasoning (The agent’s thought process): The LLM sifts through the HTML, looking for keywords like “from,”
“to,” and “date” to identify the main form fields.
8. ”
The challenge (Ambiguity in the code): Here, the agent immediately faces a problem.
9. The HTML alone doesn’t provide enough
context to know which one is the correct, visible input field.
10. Step 2: The challenge of the date picker
4/12
Comparing Text-Only and Multimodal Web Agents for Real Tasks
Perception (The agent’s view): After the agent fills in the destination, a calendar widget for selecting the date
appears on the screen.
11. ”
The challenge (Visual logic in code): This is where text-only agents almost always fail.
12. This agent has a significant
advantage as it can do both: read the underlying text of web elements and see the rendered webpage, just like a
human.

## 💡 Examples & Applications

1. This detailed walkthrough will highlight the common failure points of text-only agents and show how
a multimodal approach, like WebVoyager’s, is designed to overcome them.
2. User instruction: “Find the cheapest one-way flight from Los Angeles (LAX) to New York (JFK) for next Friday.
3. Reasoning (The agent’s thought process): The LLM sifts through the HTML, looking for keywords like “from,”
“to,” and “date” to identify the main form fields.
4. There might be multiple elements that look like an “Origin” field in the code (e.
5. , one for the
main form, another in a hidden menu, a third in an example snippet).
6. Action and potential failure: The agent chooses one of the elements that seems correct from the code and
attempts to execute an action, like Type [element_id_123]; "LAX".
7. The code for a calendar can be a maze of nested <div>s, <span>s, and difficult-to-parse
aria-label attributes.
8. The number for a specific day, like “13,” might not be directly associated with the
clickable element for that day in a way that’s obvious from the code alone.
9. Thought: “The user specified ‘next Friday.
10. I will look for an element with a date string that matches next Friday’s date, for example, ‘Friday,
September 12, 2025’.

## 🔗 Related Topics

- Architecture and design patterns
- System implementation strategies
- Performance optimization
- Scalability considerations
- Best practices and guidelines
