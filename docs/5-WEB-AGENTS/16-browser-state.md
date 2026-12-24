# Module 5.3: Managing Browser State

## Browser State Representation

Web agents need to track browser state: what's currently visible, what actions have been taken, what can be interacted with. Good state representation enables better decision-making.

**Current Page State**: What's on the screen right now?

```python
class BrowserState:
    def __init__(self):
        self.current_url = None
        self.page_title = None
        self.screenshot = None
        self.elements = []  # Clickable elements
        self.text_content = None
        self.state_hash = None
    
    def capture(self, browser):
        """Capture current browser state"""
        self.current_url = browser.get_url()
        self.page_title = browser.get_title()
        self.screenshot = browser.take_screenshot()
        self.elements = browser.find_all_interactive_elements()
        self.text_content = browser.get_all_text()
        self.state_hash = hash(self.screenshot)
    
    def __eq__(self, other):
        """Check if two states are identical"""
        return self.state_hash == other.state_hash
```

**History Tracking**: Remember what happened in previous steps.

```python
class InteractionHistory:
    def __init__(self):
        self.history = []
    
    def add_interaction(self, action, result):
        """Record an action and its outcome"""
        self.history.append({
            "action": action,
            "result": result,
            "timestamp": time.time()
        })
    
    def get_recent_actions(self, n=5):
        """Get last n actions for context"""
        return self.history[-n:] if self.history else []
    
    def detect_cycles(self):
        """Identify if agent is repeating same actions"""
        recent = self.get_recent_actions(5)
        actions = [h["action"] for h in recent]
        
        return len(actions) == len(set(actions))  # All different = no cycle
```

## Coordinate Systems

Web agents must map between multiple coordinate systems:

**Visual Coordinates**: Pixel positions on screen (100, 200).

**Element References**: Semantic references ("the search button", "first text field").

**URL and DOM**: Document structure (XPath, CSS selectors).

Agents must convert between these—visual understanding → element references → browser automation.

```python
class CoordinateMapper:
    def __init__(self, browser):
        self.browser = browser
        self.visual_to_element_map = {}
    
    def click_visual_coords(self, x, y):
        """Click based on visual coordinates from screenshot"""
        
        # Find which element is at these coordinates
        element = self.browser.element_at_coords(x, y)
        
        # Execute click
        self.browser.click(element)
    
    def describe_clickable_element(self, element):
        """Convert DOM element to human-readable description"""
        
        description = {
            "type": element.tag_name,  # button, input, a, etc.
            "text": element.text,
            "position": self.browser.get_element_position(element),
            "visible": self.browser.is_visible(element)
        }
        
        return description
```

## Form Filling and Data Entry

Properly managing form state is crucial:

```python
class FormManager:
    def __init__(self, browser):
        self.browser = browser
        self.form_state = {}
    
    def fill_form(self, form_data):
        """Fill multiple form fields"""
        
        for field_name, value in form_data.items():
            # Find the field
            field = self.browser.find_field_by_label(field_name)
            
            if field.type == "text":
                self.browser.click_field(field)
                self.browser.clear_field(field)
                self.browser.type_text(value)
            
            elif field.type == "select":
                self.browser.select_option(field, value)
            
            elif field.type == "checkbox":
                if value:
                    self.browser.check_box(field)
                else:
                    self.browser.uncheck_box(field)
            
            elif field.type == "date":
                self.browser.enter_date(field, value)
            
            # Record what we filled
            self.form_state[field_name] = value
```

## Waiting and Synchronization

Web pages load asynchronously. Agents must wait for content to appear:

```python
class WebDriverWait:
    def __init__(self, browser, timeout=10):
        self.browser = browser
        self.timeout = timeout
    
    def wait_for_element(self, selector):
        """Wait for an element to become visible"""
        start = time.time()
        
        while time.time() - start < self.timeout:
            element = self.browser.find_element(selector)
            if element and self.browser.is_visible(element):
                return element
            
            time.sleep(0.5)
        
        raise TimeoutError(f"Element {selector} not found after {self.timeout}s")
    
    def wait_for_page_load(self):
        """Wait for page to fully load"""
        # Method 1: Wait for readyState
        while self.browser.get_readyState() != "complete":
            time.sleep(0.5)
        
        # Method 2: Wait for no network activity
        # (harder, requires network monitoring)
```

## State Caching

Cache page states to avoid re-parsing:

```python
class StateCache:
    def __init__(self, max_size=100):
        self.cache = {}
        self.max_size = max_size
    
    def get_or_capture_state(self, browser, url=None):
        """Get cached state or capture new one"""
        url = url or browser.get_url()
        
        if url in self.cache:
            return self.cache[url]
        
        # Capture and cache
        state = BrowserState()
        state.capture(browser)
        
        if len(self.cache) >= self.max_size:
            # Remove oldest
            oldest_key = min(self.cache.keys())
            del self.cache[oldest_key]
        
        self.cache[url] = state
        return state
```

## Key Takeaways

- Browser state includes current page, elements, history
- Interaction history helps detect loops and understand context
- Coordinate systems connect visual → semantic → browser automation layers
- Form management requires handling different field types
- Waiting strategies handle asynchronous page loading
- State caching reduces redundant work

## See Also

- Module 5.1: Web Agents - Overview
- Module 5.2: WebVoyager - Architecture using state
- Module 5.4: Multimodal Web - Vision-based state understanding
