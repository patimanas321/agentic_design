# Module 5.1: 🌐 Web Agents Overview

## 🎯 Navigating the Web with Agents

**Web agents** are specialized AI systems designed to interact with websites like humans do. They can fill forms, click buttons, navigate menus, extract information, and complete web-based tasks without human intervention.

> **Unlike APIs**, web agents must understand visual layouts, interpret text in context, reason about navigation structures, and make decisions about interaction timing. This makes them valuable for automating tasks on sites without APIs.

---

## 🎯 Why Web Agents Matter

Many tasks require web interaction:
- Booking flights and hotels across multiple sites
- Scraping comparative pricing information
- Automated testing of web applications
- Extracting information from databases accessible only through web interfaces
- Filling out forms and applications
- Monitoring website changes

**Key Capability**: A web agent combines **computer vision** (what's on screen), **language understanding** (reading and interpreting text), and **reasoning about sequential actions**.

---

## ⚠️ Key Challenges

| Challenge | Description | Solution |
|---|---|---|
| **👀 Visual Understanding** | Interpret graphics, layouts, colors, spatial relationships | Use vision-language models |
| **⚡ Dynamic Content** | Websites change as users interact | Handle content dynamically, not static scripts |
| **🤔 Ambiguity** | Instructions require context understanding | Reason about comparisons and options |
| **⏱️ Timing** | Content loads asynchronously | Implement wait logic and timeouts |
| **❌ Error Recovery** | Websites might reject requests or require CAPTCHAs | Graceful failure handling and recovery |

---

## 🏗️ Architecture of Web Agents

A typical web agent includes:

| Component | Function |
|---|---|
| **👁️ Perception** | Screenshot current state, extract text, identify interactive elements |
| **🧠 Understanding** | Use vision-language models to interpret what's on the screen |
| **🤔 Reasoning** | Decide what action to take given the goal and current state |
| **⚡ Action** | Click, type, scroll, or wait |
| **🔧 Error Handling** | Detect failures and attempt recovery |

---

```python
import asyncio
from typing import Dict, Any
from agent_framework import Agent
from agent_framework.openai import OpenAIChatClient

async def create_web_agent() -> Dict[str, Agent]:
    """Create web agent with vision understanding and action planning."""
    # Vision-understanding agent interprets screenshots
    vision_agent = Agent(
        client=OpenAIChatClient(),
        name="VisionAnalyzer",
        instructions="Analyze website screenshots and describe interactive elements, text content, and page structure.",
    )
    
    # Decision-making agent decides what action to take
    action_agent = Agent(
        client=OpenAIChatClient(),
        name="ActionPlanner",
        instructions="Decide what browser action to take based on page analysis and goal.",
    )
    
    return {
        "vision": vision_agent,
        "action": action_agent,
    }

async def run_web_navigation_task() -> None:
    """Execute web navigation task with vision and action coordination."""
    agents = await create_web_agent()
    
    # First, analyze the page
    page_analysis = await agents["vision"].chat(
        "Take screenshot and analyze what's on the page"
    )
    
    # Then, decide action
    action_plan = await agents["action"].chat(
        f"Page analysis: {page_analysis}\nGoal: Book a flight from New York to Los Angeles\nWhat action should we take?"
    )
    
    print(f"Page analysis: {page_analysis}")
    print(f"Action plan: {action_plan}")

if __name__ == "__main__":
    asyncio.run(run_web_navigation_task())
```

## Action Types

Web agents can perform several types of actions:

**Click**: Activate a button, link, or input field. The agent identifies the element's coordinates and clicks.

**Type**: Enter text into a form field.

**Scroll**: Move up/down/left/right on the page to reveal more content.

**Wait**: Pause to allow dynamic content to load.

**Extract**: Gather information from the page and return it.

```python
import asyncio
from typing import Optional, Dict, Any
from agent_framework import Agent
from agent_framework.openai import OpenAIChatClient

class WebActionExecutor:
    """Execute web browser actions through agent coordination."""
    
    def __init__(self) -> None:
        self.browser_agent = Agent(
            client=OpenAIChatClient(),
            name="BrowserController",
            instructions="Execute browser actions: click, type, scroll, wait, extract information.",
        )
    
    async def click(self, element_location: str) -> str:
        """Click an element on the page."""
        response = await self.browser_agent.chat(
            f"Click on the element at: {element_location}"
        )
        return response
    
    async def type_text(self, field_location: str, text: str) -> str:
        """Type into a field."""
        response = await self.browser_agent.chat(
            f"Click field at {field_location} and type: {text}"
        )
        return response
    
    async def scroll(self, direction: str = 'down', amount: int = 3) -> str:
        """Scroll the page."""
        response = await self.browser_agent.chat(
            f"Scroll {direction} by {amount} pixels"
        )
        return response
    
    async def wait(self, seconds: float = 2) -> str:
        """Wait for content to load."""
        await asyncio.sleep(seconds)
        return f"Waited {seconds} seconds for page to load"
    
    async def extract_info(self, element_selector: str) -> str:
        """Extract text from an element."""
        response = await self.browser_agent.chat(
            f"Extract text from element: {element_selector}"
        )
        return response

# Example usage
async def main() -> None:
    executor = WebActionExecutor()
    
    # Execute web actions in sequence
    result1 = await executor.click("submit_button")
    result2 = await executor.type_text("search_field", "flights to LA")
    result3 = await executor.wait(2.0)
    
    print(f"Click result: {result1}")
    print(f"Type result: {result2}")
    print(f"Wait result: {result3}")

if __name__ == "__main__":
    asyncio.run(main())
```

## Vision-Language Models for Web Understanding

Modern web agents use vision-language models (VLMs) that can understand both images and text to interpret web pages.

The agent shows the VLM a screenshot and asks: "What's on this page? What can I click? What do the labels say?"

The VLM uses visual understanding to identify buttons, forms, links, and text, combined with language understanding to explain what each element does.

## Grounding in Web Context

Agents must ground their understanding in real web content, not hallucinate:

```python
import asyncio
from typing import Dict, Any
from agent_framework import Agent
from agent_framework.openai import OpenAIChatClient

async def ground_web_understanding(visionlm_description: str, ocr_text: str) -> Dict[str, Any]:
    """Verify VLM understanding against actual OCR text."""
    # Verification agent checks if LLM understanding matches reality
    verifier = Agent(
        client=OpenAIChatClient(),
        name="Verifier",
        instructions="Verify that VLM descriptions match actual OCR text from screenshots.",
    )
    
    # Send verification request
    verification_result = await verifier.chat(
        f"VLM said: '{visionlm_description}'\n\n"
        f"Actual OCR text: '{ocr_text}'\n\n"
        "Does the VLM description match the actual content? Flag any hallucinations."
    )
    
    return {
        "visionlm_description": visionlm_description,
        "actual_text": ocr_text,
        "verification": verification_result,
        "is_grounded": "matches" in verification_result.lower()
    }

async def main() -> None:
    # Verify VLM understanding
    result = await ground_web_understanding(
        visionlm_description="There's a blue login button in the top-right",
        ocr_text="Sign In | Register | Help | Contact Us"
    )
    print(f"Grounded: {result['is_grounded']}")

if __name__ == "__main__":
    asyncio.run(main())
```

## 🎯 Key Takeaways

✅ **Web agents automate** browser interactions for tasks requiring human-like navigation

✅ **They combine vision, language understanding, and reasoning** to decide actions

✅ **Perception → Understanding → Reasoning → Action → Error Handling** cycle

✅ **Action types** include click, type, scroll, wait, extract

✅ **Vision-language models** enable understanding complex visual layouts

✅ **Grounding in actual page content** prevents hallucination

✅ **Handling dynamics, errors, and timing** is essential for reliability
