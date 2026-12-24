# Module 5.4: 🎨 Multimodal Web Navigation

---

## 🎯 Combining Vision and Language

Web agents that use both vision (screenshots) and language (text extraction and reasoning) are more effective than either alone.

**Vision**: Understand layout, colors, button shapes, spatial relationships

**Language**: Extract exact text, understand semantic meaning, make comparisons

Together: "The red button in the top-right corner labeled 'Search' should be clicked" combines visual and textual understanding.

---

## 🎯 Vision-Language Models for Web Tasks

Modern VLMs can analyze screenshots and answer questions about them.

```python
from autogen import AssistantAgent, ConversableAgent

# Web Vision-Language Model agent using MAF
class WebVLMAgent:
    def __init__(self):
        self.visionlm = AssistantAgent(
            name="WebVisionLM",
            llm_config={"model": "gpt-4-vision", "api_key": "YOUR_API_KEY"},
            system_message="Analyze screenshots and answer visual questions. Locate elements, extract data, understand layouts."
        )
    
    def analyze_screenshot(self, screenshot_desc: str, question: str):
        # Ask VLM to analyze screenshot
        self.visionlm.receive_message({
            "role": "user",
            "content": f"Screenshot: {screenshot_desc}\n\nQuestion: {question}"
        })
        return self.visionlm.chat_messages[-1]['content'] if self.visionlm.chat_messages else "Analyzed"
    
    def find_element_in_screenshot(self, screenshot_desc: str, element_description: str):
        # Locate element visually
        self.visionlm.receive_message({
            "role": "user",
            "content": f"Screenshot: {screenshot_desc}\n\nFind this element: {element_description}\nReturn coordinates."
        })
        return self.visionlm.chat_messages[-1]['content'] if self.visionlm.chat_messages else "Not found"
    
    def extract_table_data(self, screenshot_desc: str):
        # Extract structured data from table
        self.visionlm.receive_message({
            "role": "user",
            "content": f"Screenshot: {screenshot_desc}\n\nExtract all table data as structured rows and columns."
        })
        return self.visionlm.chat_messages[-1]['content'] if self.visionlm.chat_messages else "No data"

# Example usage
vlm = WebVLMAgent()
vlm.analyze_screenshot("Flight search results page", "What buttons are available?")
buttons = vlm.analyze_screenshot("Flight page", "List all clickable buttons")
element_coords = vlm.find_element_in_screenshot("Flight page", "blue search button")
table = vlm.extract_table_data("Price comparison table screenshot")
```

---

## 🎯 Multi-Step Visual Reasoning

Complex tasks require reasoning about multiple screenshots over time:

```python
from autogen import AssistantAgent, GroupChat, GroupChatManager

# Multi-step visual reasoning with MAF
class VisualReasoningAgentMAF:
    def __init__(self):
        self.reasoning_agent = AssistantAgent(
            name="VisualReasoner",
            llm_config={"model": "gpt-4-vision", "api_key": "YOUR_API_KEY"},
            system_message="Reason about multiple screenshots. Compare pages, understand changes, answer complex queries."
        )
    
    def compare_pages(self, before_desc: str, after_desc: str):
        # Understand what changed between screenshots
        self.reasoning_agent.receive_message({
            "role": "user",
            "content": f"Before: {before_desc}\nAfter: {after_desc}\nWhat changed on the page?"
        })
        return self.reasoning_agent.chat_messages[-1]['content'] if self.reasoning_agent.chat_messages else "Analyzed"
    
    def answer_complex_query(self, screenshots_desc: list, query: str):
        # Answer questions requiring multiple screenshots
        screenshots_text = "\n".join([f"Screenshot {i}: {desc}" for i, desc in enumerate(screenshots_desc)])
        self.reasoning_agent.receive_message({
            "role": "user",
            "content": f"Screenshots:\n{screenshots_text}\n\nAnswer: {query}"
        })
        return self.reasoning_agent.chat_messages[-1]['content'] if self.reasoning_agent.chat_messages else "No answer"

# Example: Compare before/after screenshots
reasoner = VisualReasoningAgentMAF()
changes = reasoner.compare_pages("Search page with results", "Same page after clicking filter")
answer = reasoner.answer_complex_query(
    ["Flight card 1: $500", "Flight card 2: $400", "Flight card 3: $600"],
    "What is the cheapest flight?"
)
```

---

## 🎯 Skill Transfer Between Similar Pages

Similar web interfaces (different airlines, hotels) have comparable structures. Skills learned on one site can transfer to another.

```python
class SkillTransfer:
    def learn_site_pattern(self, site_screenshots):
        """Learn visual patterns from site"""
        # Analyze: button placement, form structure, layout
        
        pattern = {
            "search_button_location": "top_right",
            "filters_on_left": True,
            "results_in_grid": True
        }
        
        return pattern
    
    def apply_to_new_site(self, new_site_pattern):
        """Use learned patterns on new site"""
        # Adjust skills based on differences
        
        adaptations = {}
        if new_site_pattern["search_button_location"] != "top_right":
            adaptations["search_location"] = new_site_pattern["search_button_location"]
        
        return adaptations
```

---

## 🎯 Handling Dynamic Content

Modern web pages load content dynamically. Agents must wait for and understand newly loaded content:

```python
class DynamicContentHandler:
    def wait_for_new_content(self, before_screenshot):
        """Wait for page changes after action"""
        
        for attempt in range(10):
            current_screenshot = take_screenshot()
            
            if self.has_changed(before_screenshot, current_screenshot):
                return current_screenshot
            
            time.sleep(1)
        
        # Content didn't change
        return None
    
    def has_changed(self, before, after):
        """Detect if screenshots are visually different"""
        
        # Method: compare image hashes
        hash_before = imagehash.average_hash(before)
        hash_after = imagehash.average_hash(after)
        
        difference = abs(hash_before - hash_after)
        return difference > threshold
```

---

## 🏗️ Extracting Structured Data

Convert visual information to structured format:

```python
class DataExtractor:
    def extract_product_listings(self, screenshot):
        """Extract products from listing page"""
        
        # Use VLM to identify individual products
        products = self.vLM.detect_objects(
            screenshot,
            class_name="product_card"
        )
        
        # Extract details from each product
        product_data = []
        for product in products:
            data = self.vLM.extract_object_text(
                screenshot,
                product['coordinates'],
                fields=['name', 'price', 'rating', 'image']
            )
            product_data.append(data)
        
        return product_data
    
    def extract_comparison_data(self, screenshots):
        """Extract data from multiple options for comparison"""
        
        all_data = []
        for screenshot in screenshots:
            data = self.extract_product_listings(screenshot)
            all_data.extend(data)
        
        # Normalize and compare
        normalized = self.normalize_comparison_data(all_data)
        return sorted(normalized, key=lambda x: x['price'])
```

---

## 🎯 Key Takeaways

✅ **Combining vision and language** enables richer understanding

✅ **VLMs can analyze screenshots** and locate elements

✅ **Multi-step reasoning** across screenshots reveals page changes

✅ **Skills learned** on one site can transfer to similar sites

✅ **Dynamic content** requires waiting for and recognizing changes

✅ **Structured data extraction** converts visual info to usable form

✅ **Multimodal agents** are more robust than text-only or vision-only
