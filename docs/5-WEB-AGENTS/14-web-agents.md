# Module 5.1: Web Agents Overview

## Navigating the Web with Agents

Web agents are specialized AI systems designed to interact with websites like humans do. They can fill forms, click buttons, navigate menus, extract information, and complete web-based tasks without human intervention.

Unlike APIs which provide structured access to data, web agents must understand visual layouts, interpret text in context, reason about navigation structures, and make decisions about interaction timing. This makes web agents valuable for automating tasks on sites without APIs.

## Why Web Agents Matter

Many tasks require web interaction:
- Booking flights and hotels across multiple sites
- Scraping comparative pricing information
- Automated testing of web applications
- Extracting information from databases accessible only through web interfaces
- Filling out forms and applications
- Monitoring website changes

A web agent combines computer vision (understanding what's on screen), language understanding (reading and interpreting text), and reasoning about sequential actions.

## Key Challenges

**Visual Understanding**: Agents must interpret graphics, layouts, colors, and spatial relationships. Where's the submit button? Is this form field required?

**Dynamic Content**: Websites change as users interact. After clicking a button, new content appears. Agents must handle this dynamically, not just execute a fixed script.

**Ambiguity**: Instructions like "find the cheapest flight" require understanding context and comparing options across the page.

**Timing**: Some websites require waiting for content to load. Agents must wait appropriately without timeout failures.

**Errors**: Websites might reject requests, require CAPTCHAs, or return unexpected results. Agents must recover gracefully.

## Architecture of Web Agents

A typical web agent includes:

**Perception**: Screenshot the current state, extract text, identify interactive elements.

**Understanding**: Use vision-language models to interpret what's on the screen and what actions are possible.

**Reasoning**: Decide what action to take given the goal and current state.

**Action**: Click, type, scroll, or wait.

**Error Handling**: Detect failures and attempt recovery.

```python
class WebAgent:
    def __init__(self, model, browser):
        self.model = model  # Vision-language model
        self.browser = browser
        self.action_history = []
    
    def run(self, goal):
        """Execute goal-directed web navigation"""
        
        while not self.is_goal_complete(goal):
            # Perception: What's on screen?
            screenshot = self.browser.take_screenshot()
            page_state = self.browser.get_page_state()
            
            # Understanding: What can I do?
            understanding = self.model.understand_page(screenshot, page_state)
            
            # Reasoning: What should I do?
            action = self.decide_action(goal, understanding)
            
            # Action: Do it
            self.execute_action(action)
            self.action_history.append(action)
            
            # Safety check: prevent infinite loops
            if len(self.action_history) > 100:
                return "Max actions reached"
        
        return self.get_result()
    
    def decide_action(self, goal, understanding):
        """Decide next action based on page understanding"""
        
        prompt = f"""
        Current goal: {goal}
        
        What I can see on the page:
        {understanding['description']}
        
        Available interactive elements:
        {understanding['clickable_elements']}
        
        Text content:
        {understanding['text']}
        
        What should I do next?
        """
        
        action_plan = self.model.reason(prompt)
        return self.parse_action(action_plan)
```

## Action Types

Web agents can perform several types of actions:

**Click**: Activate a button, link, or input field. The agent identifies the element's coordinates and clicks.

**Type**: Enter text into a form field.

**Scroll**: Move up/down/left/right on the page to reveal more content.

**Wait**: Pause to allow dynamic content to load.

**Extract**: Gather information from the page and return it.

```python
class WebActions:
    @staticmethod
    def click(browser, element_coords):
        """Click an element"""
        x, y = element_coords
        browser.click(x, y)
    
    @staticmethod
    def type_text(browser, field_coords, text):
        """Type into a field"""
        x, y = field_coords
        browser.click(x, y)
        browser.type_text(text)
    
    @staticmethod
    def scroll(browser, direction='down', amount=3):
        """Scroll the page"""
        browser.scroll(direction, amount)
    
    @staticmethod
    def wait(browser, seconds=2):
        """Wait for content to load"""
        time.sleep(seconds)
    
    @staticmethod
    def extract_info(browser, element_selector):
        """Extract text or data from element"""
        return browser.get_element_text(element_selector)
```

## Vision-Language Models for Web Understanding

Modern web agents use vision-language models (VLMs) that can understand both images and text to interpret web pages.

The agent shows the VLM a screenshot and asks: "What's on this page? What can I click? What do the labels say?"

The VLM uses visual understanding to identify buttons, forms, links, and text, combined with language understanding to explain what each element does.

## Grounding in Web Context

Agents must ground their understanding in real web content, not hallucinate:

```python
def ground_understanding(screenshot, vLM_description):
    """Verify that VLM understanding matches actual page"""
    
    # VLM says "There's a login button"
    # Verify it's actually in the screenshot
    
    # OCR the screenshot to get actual text
    actual_text = ocr_screenshot(screenshot)
    
    # Check if VLM's description aligns with actual content
    if "login" in actual_text or "Sign In" in actual_text:
        # VLM was correct
        return True
    else:
        # VLM hallucinated
        return False
```

## Key Takeaways

- Web agents automate browser interactions for tasks requiring human-like navigation
- They combine vision, language understanding, and reasoning to decide actions
- Perception → Understanding → Reasoning → Action → Error Handling cycle
- Action types include click, type, scroll, wait, extract
- Vision-language models enable understanding complex visual layouts
- Grounding in actual page content prevents hallucination
- Handling dynamics, errors, and timing is essential for reliability

## See Also

- Module 5.2: WebVoyager - Specific web agent architecture
- Module 5.3: Browser State - Managing interaction history
- Module 5.4: Multimodal Web - Vision + text understanding
