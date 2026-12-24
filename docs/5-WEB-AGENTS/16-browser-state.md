# Module 5.3: 💾 Managing Browser State

---

## 🎯 Browser State Representation

Web agents need to track browser state: what's currently visible, what actions have been taken, what can be interacted with. Good state representation enables better decision-making.

**Current Page State**: What's on the screen right now?

```python
from autogen import ConversableAgent, AssistantAgent, GroupChat, GroupChatManager

# Browser state management and tracking with MAF
class BrowserStateManagerMAF:
    def __init__(self):
        # State tracker maintains browser state across interactions
        self.state_tracker = AssistantAgent(
            name="StateTracker",
            llm_config={"model": "gpt-4", "api_key": "YOUR_API_KEY"},
            system_message="Track browser state: URL, page title, screenshot hash, clickable elements, text content."
        )
        
        # History tracker maintains interaction history
        self.history_tracker = AssistantAgent(
            name="HistoryTracker",
            llm_config={"model": "gpt-4", "api_key": "YOUR_API_KEY"},
            system_message="Track interaction history and detect cycles or repetitive patterns."
        )
        
        # Cycle detector prevents infinite loops
        self.cycle_detector = AssistantAgent(
            name="CycleDetector",
            llm_config={"model": "gpt-4", "api_key": "YOUR_API_KEY"},
            system_message="Detect if agent is repeating same actions. Alert when cycles are detected."
        )
    
    def capture_state(self, browser_state_desc: str):
        # Record current browser state via chat_messages
        self.state_tracker.receive_message({
            "role": "user",
            "content": f"Capture browser state: {browser_state_desc}"
        })
        return self.state_tracker.chat_messages[-1]['content'] if self.state_tracker.chat_messages else "State captured"
    
    def track_interaction(self, action: str, result: str):
        # Record action and result
        self.history_tracker.receive_message({
            "role": "user",
            "content": f"Action: {action}\nResult: {result}\nAdd to history."
        })
        return self.history_tracker.chat_messages[-1]['content'] if self.history_tracker.chat_messages else "Tracked"
    
    def check_cycles(self):
        # Check for repetitive patterns via cycle detector
        self.cycle_detector.receive_message({
            "role": "user",
            "content": f"Recent actions: {self.history_tracker.chat_messages[-3:]}\nAre we in a cycle?"
        })
        return self.cycle_detector.chat_messages[-1]['content'] if self.cycle_detector.chat_messages else "No cycle"

# Example usage
state_manager = BrowserStateManagerMAF()
state_manager.capture_state("URL: google.com, Title: Google Search, Elements: 15 clickable")
state_manager.track_interaction("Click search box", "Search box focused")
cycle_check = state_manager.check_cycles()
```

**History Tracking**: Remember what happened in previous steps.

```python
from autogen import AssistantAgent, ConversableAgent

# Interaction history tracking with MAF
class InteractionHistoryMAF:
    def __init__(self):
        self.history_manager = AssistantAgent(
            name="HistoryManager",
            llm_config={"model": "gpt-4", "api_key": "YOUR_API_KEY"},
            system_message="Maintain complete interaction history. Record actions, results, timestamps, and detect patterns."
        )
    
    def add_interaction(self, action: str, result: str):
        # Record interaction via agent
        self.history_manager.receive_message({
            "role": "user",
            "content": f"Record: Action: '{action}' → Result: '{result}'"
        })
        return self.history_manager.chat_messages[-1]['content'] if self.history_manager.chat_messages else "Added"
    
    def get_recent_actions(self, n: int = 5):
        # Retrieve recent actions from chat_messages
        self.history_manager.receive_message({
            "role": "user",
            "content": f"Get last {n} actions from history"
        })
        return self.history_manager.chat_messages[-1]['content'] if self.history_manager.chat_messages else "No history"
    
    def detect_cycles(self):
        # Check for repetitive patterns
        self.history_manager.receive_message({
            "role": "user",
            "content": "Detect if recent actions form a cycle. Are we repeating?"
        })
        return self.history_manager.chat_messages[-1]['content'] if self.history_manager.chat_messages else "No cycle detected"

# Example
history = InteractionHistoryMAF()
history.add_interaction("Click search button", "Search field activated")
history.add_interaction("Type 'flights'", "Text entered")
history.add_interaction("Press Enter", "Results displayed")
recent = history.get_recent_actions(3)
cycles = history.detect_cycles()
```

---

## 🏗️ Coordinate Systems

Web agents must map between multiple coordinate systems:

**Visual Coordinates**: Pixel positions on screen (100, 200).

**Element References**: Semantic references ("the search button", "first text field").

**URL and DOM**: Document structure (XPath, CSS selectors).

Agents must convert between these—visual understanding → element references → browser automation.

```python
from autogen import AssistantAgent, ConversableAgent

# Coordinate mapping with MAF
class CoordinateMapperMAF:
    def __init__(self):
        self.mapper = AssistantAgent(
            name="CoordinateMapper",
            llm_config={"model": "gpt-4", "api_key": "YOUR_API_KEY"},
            system_message="Map between visual coordinates, element references, and DOM selectors. "
                          "Convert screenshot pixel coords to clickable elements."
        )
    
    def click_visual_coords(self, x: int, y: int):
        # Map visual coordinates to element and click
        self.mapper.receive_message({
            "role": "user",
            "content": f"Click at visual coordinates ({x}, {y}). Find element and execute click."
        })
        return self.mapper.chat_messages[-1]['content'] if self.mapper.chat_messages else "Clicked"
    
    def describe_clickable_element(self, element_desc: str):
        # Convert element to human-readable description
        self.mapper.receive_message({
            "role": "user",
            "content": f"Describe this element: {element_desc}. What type, text, position, visibility?"
        })
        return self.mapper.chat_messages[-1]['content'] if self.mapper.chat_messages else "Described"

# Example
mapper = CoordinateMapperMAF()
mapper.click_visual_coords(100, 200)
mapper.describe_clickable_element("submit button")
```

---

## 🎯 Form Filling and Data Entry

Properly managing form state is crucial:

```python
from autogen import AssistantAgent

# Form management with MAF
class FormManagerMAF:
    def __init__(self):
        self.form_manager = AssistantAgent(
            name="FormManager",
            llm_config={"model": "gpt-4", "api_key": "YOUR_API_KEY"},
            system_message="Manage web form filling. Handle text fields, selects, checkboxes, dates. Track form state."
        )
    
    def fill_form(self, form_data: dict):
        # Fill form via agent coordination
        self.form_manager.receive_message({
            "role": "user",
            "content": f"Fill form with this data: {form_data}. Handle different field types appropriately."
        })
        return self.form_manager.chat_messages[-1]['content'] if self.form_manager.chat_messages else "Form filled"
    
    def get_form_state(self):
        # Get current form values from agent's tracked state
        self.form_manager.receive_message({
            "role": "user",
            "content": "What is the current state of the form? What values have been filled?"
        })
        return self.form_manager.chat_messages[-1]['content'] if self.form_manager.chat_messages else "No state"

# Example: Fill flight booking form
form_mgr = FormManagerMAF()
form_data = {
    "departure_city": "New York",
    "destination_city": "Los Angeles",
    "date": "2024-12-25",
    "round_trip": True
}
form_mgr.fill_form(form_data)
state = form_mgr.get_form_state()
```

---

## 🎯 Waiting and Synchronization

Web pages load asynchronously. Agents must wait for content to appear:

```python
from autogen import AssistantAgent
import asyncio

# Waiting and synchronization with MAF
class WebSynchronizationMAF:
    def __init__(self):
        self.sync_manager = AssistantAgent(
            name="SyncManager",
            llm_config={"model": "gpt-4", "api_key": "YOUR_API_KEY"},
            system_message="Manage web synchronization: wait for elements, page loads, network quiet. Handle timeouts gracefully."
        )
    
    def wait_for_element(self, selector: str, timeout: int = 10):
        # Wait for element via agent
        self.sync_manager.receive_message({
            "role": "user",
            "content": f"Wait for element '{selector}' to be visible. Timeout after {timeout}s."
        })
        return self.sync_manager.chat_messages[-1]['content'] if self.sync_manager.chat_messages else "Element found"
    
    def wait_for_page_load(self):
        # Wait for page to fully load
        self.sync_manager.receive_message({
            "role": "user",
            "content": "Wait for page to fully load. Check readyState and network activity."
        })
        return self.sync_manager.chat_messages[-1]['content'] if self.sync_manager.chat_messages else "Page loaded"
    
    def wait_for_network_quiet(self, timeout: int = 5):
        # Wait for network activity to stop
        self.sync_manager.receive_message({
            "role": "user",
            "content": f"Wait for network to be quiet (no pending requests) for {timeout}s."
        })
        return self.sync_manager.chat_messages[-1]['content'] if self.sync_manager.chat_messages else "Network quiet"

# Example usage
sync = WebSynchronizationMAF()
sync.wait_for_element("search_results", timeout=10)
sync.wait_for_page_load()
sync.wait_for_network_quiet()
```

---

## 🎯 State Caching

Cache page states to avoid re-parsing:

```python
from autogen import AssistantAgent

# State caching with MAF
class StateCacheMAF:
    def __init__(self, max_size: int = 100):
        self.cache_manager = AssistantAgent(
            name="CacheManager",
            llm_config={"model": "gpt-4", "api_key": "YOUR_API_KEY"},
            system_message="Manage browser state caching. Store states by URL. Retrieve cached states to avoid re-parsing."
        )
        self.max_size = max_size
    
    def get_or_capture_state(self, url: str, page_desc: str):
        # Check cache or capture new state via agent
        self.cache_manager.receive_message({
            "role": "user",
            "content": f"For URL '{url}', get cached state if available. If not, capture: {page_desc}"
        })
        return self.cache_manager.chat_messages[-1]['content'] if self.cache_manager.chat_messages else "State retrieved"
    
    def clear_old_entries(self):
        # Remove old entries if cache is full
        self.cache_manager.receive_message({
            "role": "user",
            "content": f"Check cache size. If > {self.max_size}, remove oldest entries."
        })
        return self.cache_manager.chat_messages[-1]['content'] if self.cache_manager.chat_messages else "Cache cleared"

# Example
cache = StateCacheMAF(max_size=100)
state = cache.get_or_capture_state("https://google.com", "Google homepage with search box")
cache.clear_old_entries()
```

---

## 🎯 Key Takeaways

✅ **Browser state** includes current page, elements, history

✅ **Interaction history** helps detect loops and understand context

✅ **Coordinate systems** connect visual → semantic → browser automation layers

✅ **Form management** requires handling different field types

✅ **Waiting strategies** handle asynchronous page loading

✅ **State caching** reduces redundant work
