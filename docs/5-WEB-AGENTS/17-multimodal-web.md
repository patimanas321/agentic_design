# Module 5.4: Multimodal Web Navigation

## Combining Vision and Language

Web agents that use both vision (screenshots) and language (text extraction and reasoning) are more effective than either alone.

**Vision**: Understand layout, colors, button shapes, spatial relationships

**Language**: Extract exact text, understand semantic meaning, make comparisons

Together: "The red button in the top-right corner labeled 'Search' should be clicked" combines visual and textual understanding.

## Vision-Language Models for Web Tasks

Modern VLMs can analyze screenshots and answer questions about them.

```python
class WebVLM:
    def __init__(self, model):
        self.model = model  # Vision-language model
    
    def analyze_screenshot(self, screenshot, question):
        """Answer question about screenshot"""
        # Question examples:
        # "What buttons are on this page?"
        # "Find the input field for email address"
        # "What's the main heading?"
        
        answer = self.model.answer_question(screenshot, question)
        return answer
    
    def find_element_in_screenshot(self, screenshot, description):
        """Locate element based on visual description"""
        # Description: "red submit button in lower right"
        # Returns: (x, y) coordinates
        
        response = self.model.locate_object(screenshot, description)
        return response['coordinates']
    
    def extract_table_data(self, screenshot):
        """Extract structured data from visual table"""
        # Identify table structure visually
        # Extract all rows and columns
        
        table_data = self.model.extract_table(screenshot)
        return table_data
```

## Multi-Step Visual Reasoning

Complex tasks require reasoning about multiple screenshots over time:

```python
class VisualReasoningAgent:
    def __init__(self, vLM):
        self.vLM = vLM
        self.interaction_trace = []
    
    def compare_pages(self, before_screenshot, after_screenshot):
        """Understand what changed after an action"""
        
        analysis = self.vLM.compare_images(
            before_screenshot,
            after_screenshot,
            question="What changed on the page?"
        )
        
        return analysis
    
    def answer_complex_query(self, screenshots, query):
        """Answer questions requiring multiple screenshots"""
        # Query: "What's the cheapest flight option?"
        # Requires: understanding multiple flight cards
        
        answer = self.vLM.multi_image_reasoning(
            screenshots,
            query
        )
        
        return answer
```

## Skill Transfer Between Similar Pages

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

## Handling Dynamic Content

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

## Extracting Structured Data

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

## Key Takeaways

- Combining vision and language enables richer understanding
- VLMs can analyze screenshots and locate elements
- Multi-step reasoning across screenshots reveals page changes
- Skills learned on one site can transfer to similar sites
- Dynamic content requires waiting for and recognizing changes
- Structured data extraction converts visual info to usable form
- Multimodal agents are more robust than text-only or vision-only

## See Also

- Module 5.1: Web Agents - Foundational concepts
- Module 5.2: WebVoyager - Architecture using multimodal reasoning
- Module 6: Multimodal Systems - Deeper vision-language integration
