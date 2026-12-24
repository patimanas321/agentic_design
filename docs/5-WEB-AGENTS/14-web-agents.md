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

---```python
from autogen import AssistantAgent, UserProxyAgent, GroupChat, GroupChatManager
import base64

# Web agent using MAF for browser automation coordination
def create_web_agent():
    # Vision-understanding agent interprets screenshots
    vision_agent = AssistantAgent(
        name="VisionAnalyzer",
        llm_config={"model": "gpt-4-vision", "api_key": "YOUR_API_KEY"},
        system_message="You analyze website screenshots and describe interactive elements, text content, and page structure."
    )
    
    # Decision-making agent decides what action to take
    action_agent = AssistantAgent(
        name="ActionPlanner",
        llm_config={"model": "gpt-4", "api_key": "YOUR_API_KEY"},
        system_message="You decide what web action to take (click, type, scroll) based on goal and page understanding."
    )
    
    # Executor agent performs browser actions
    executor = UserProxyAgent(
        name="BrowserExecutor",
        human_input_mode="NEVER",
        code_execution_config={"work_dir": "tmp"},
        system_message="You execute browser actions and report results."
    )
    
    # Create multi-agent web navigation system
    groupchat = GroupChat(
        agents=[vision_agent, action_agent, executor],
        messages=[],
        max_round=10,
    )
    
    return GroupChatManager(groupchat=groupchat, llm_config={"model": "gpt-4"})

# Run web navigation task
manager = create_web_agent()

# Start web task - all agents' chat_messages track progress
vision_agent = manager.agents[0]
vision_agent.initiate_chat(
    manager,
    message="Current goal: Book a flight from New York to Los Angeles\n"
            "Take screenshot and analyze what's on the page"
)

# Access conversation history via chat_messages
print("Web navigation history:")
for msg in vision_agent.chat_messages:
    print(f"{msg['role']}: {msg['content'][:100]}...")
```

## Action Types

Web agents can perform several types of actions:

**Click**: Activate a button, link, or input field. The agent identifies the element's coordinates and clicks.

**Type**: Enter text into a form field.

**Scroll**: Move up/down/left/right on the page to reveal more content.

**Wait**: Pause to allow dynamic content to load.

**Extract**: Gather information from the page and return it.

```python
from autogen import AssistantAgent, ConversableAgent

# Web action execution agent using MAF
class WebActionExecutor:
    def __init__(self):
        self.browser_agent = AssistantAgent(
            name="BrowserController",
            llm_config={"model": "gpt-4", "api_key": "YOUR_API_KEY"},
            system_message="You execute browser actions: click, type, scroll, wait, extract information."
        )
    
    @staticmethod
    def click(browser_agent, element_location: str):
        """Click an element on the page"""
        browser_agent.receive_message({
            "role": "user",
            "content": f"Click on the element at: {element_location}"
        })
        return browser_agent.chat_messages[-1]['content'] if browser_agent.chat_messages else "Clicked"
    
    @staticmethod
    def type_text(browser_agent, field_location: str, text: str):
        """Type into a field"""
        browser_agent.receive_message({
            "role": "user",
            "content": f"Click field at {field_location} and type: {text}"
        })
        return browser_agent.chat_messages[-1]['content'] if browser_agent.chat_messages else "Text entered"
    
    @staticmethod
    def scroll(browser_agent, direction: str = 'down', amount: int = 3):
        """Scroll the page"""
        browser_agent.receive_message({
            "role": "user",
            "content": f"Scroll {direction} by {amount} pixels"
        })
        return browser_agent.chat_messages[-1]['content'] if browser_agent.chat_messages else "Scrolled"
    
    @staticmethod
    def wait(browser_agent, seconds: float = 2):
        """Wait for content to load"""
        browser_agent.receive_message({
            "role": "user",
            "content": f"Wait {seconds} seconds for page to load"
        })
        return browser_agent.chat_messages[-1]['content'] if browser_agent.chat_messages else "Waited"
    
    @staticmethod
    def extract_info(browser_agent, element_selector: str):
        """Extract text from an element"""
        browser_agent.receive_message({
            "role": "user",
            "content": f"Extract text from element: {element_selector}"
        })
        return browser_agent.chat_messages[-1]['content'] if browser_agent.chat_messages else "Text extracted"

# Example usage
executor = WebActionExecutor()
result = executor.click(executor.browser_agent, "submit_button")
result = executor.type_text(executor.browser_agent, "search_field", "flights to LA")
```

## Vision-Language Models for Web Understanding

Modern web agents use vision-language models (VLMs) that can understand both images and text to interpret web pages.

The agent shows the VLM a screenshot and asks: "What's on this page? What can I click? What do the labels say?"

The VLM uses visual understanding to identify buttons, forms, links, and text, combined with language understanding to explain what each element does.

## Grounding in Web Context

Agents must ground their understanding in real web content, not hallucinate:

```python
from autogen import AssistantAgent, ConversableAgent

# Grounding VLM understanding in actual web content using MAF
def ground_web_understanding(visionlm_description: str, ocr_text: str):
    # Verification agent checks if LLM understanding matches reality
    verifier = AssistantAgent(
        name="Verifier",
        llm_config={"model": "gpt-4", "api_key": "YOUR_API_KEY"},
        system_message="You verify that VLM descriptions match actual OCR text from screenshots. "
                      "Flag hallucinations and inconsistencies."
    )
    
    # Send verification request via chat_messages
    verifier.receive_message({
        "role": "user",
        "content": f"VLM said: '{visionlm_description}'\n\nActual OCR text: '{ocr_text}'\n\n"
                  f"Does the VLM description match the actual content? Flag any hallucinations."
    })
    
    # Get verification result from agent's chat_messages
    verification_result = verifier.chat_messages[-1]['content'] if verifier.chat_messages else "Unverified"
    
    return {
        "visionlm_description": visionlm_description,
        "actual_text": ocr_text,
        "verification": verification_result,
        "is_grounded": "matches" in verification_result.lower()
    }

# Example: Verify VLM understanding
result = ground_web_understanding(
    visionlm_description="There's a blue login button in the top-right",
    ocr_text="Sign In | Register | Help | Contact Us"
)
print(f"Grounded: {result['is_grounded']}")
```

## 🎯 Key Takeaways

✅ **Web agents automate** browser interactions for tasks requiring human-like navigation

✅ **They combine vision, language understanding, and reasoning** to decide actions

✅ **Perception → Understanding → Reasoning → Action → Error Handling** cycle

✅ **Action types** include click, type, scroll, wait, extract

✅ **Vision-language models** enable understanding complex visual layouts

✅ **Grounding in actual page content** prevents hallucination

✅ **Handling dynamics, errors, and timing** is essential for reliability
