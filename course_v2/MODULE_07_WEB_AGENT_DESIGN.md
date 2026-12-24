# Module 7: Web Agent Design

## Learning Objectives
- Understand web agent capabilities and limitations
- Design agents that interact with web interfaces
- Implement web navigation and form filling logic
- Handle dynamic content and JavaScript-heavy sites
- Extract structured data from unstructured web content
- Design robust web scraping and interaction patterns

## Table of Contents
1. [Web Agent Fundamentals](#web-agent-fundamentals)
2. [Navigation Strategies](#navigation-strategies)
3. [DOM Interaction Patterns](#dom-interaction-patterns)
4. [Data Extraction Techniques](#data-extraction-techniques)
5. [Handling Dynamic Content](#handling-dynamic-content)
6. [Web Agent Architecture](#web-agent-architecture)
7. [Performance and Reliability](#performance-and-reliability)
8. [Key Takeaways](#key-takeaways)

## Web Agent Fundamentals

### What is a Web Agent?
A web agent is an autonomous system that:
- Navigates web applications and websites
- Interacts with forms, buttons, and dynamic content
- Extracts and processes information
- Makes decisions based on observed state
- Completes multi-step tasks without human intervention

### Key Capabilities

#### 1. Environment Perception
```
Web Browser
    │
    ├─ DOM Structure
    ├─ Page Layout
    ├─ Dynamic Content
    ├─ Forms & Input Fields
    ├─ Buttons & Links
    └─ JavaScript State

Agent perceives via:
✓ DOM queries (querySelector, etc.)
✓ XPath expressions
✓ CSS selectors
✓ Visual layout information
✓ Page state detection
```

#### 2. Action Execution
```
Agent can perform:
✓ Navigate URLs
✓ Click elements
✓ Fill text inputs
✓ Select dropdowns
✓ Submit forms
✓ Scroll and pan
✓ Hover over elements
✓ Wait for content loading
```

#### 3. Decision Making
```
Perception → Reasoning → Action Selection → Execution → Verification
  "What do     "What should   "Which action   "Execute    "Did it
   I see?"      I do?"         best fits?"     the action"  work?"
```

## Navigation Strategies

### Strategy 1: URL-Based Navigation
```python
class URLNavigator:
    """Direct URL-based navigation"""
    
    def __init__(self, browser):
        self.browser = browser
        
    async def goto(self, url: str, wait_until: str = "networkidle"):
        """Navigate to URL and wait for page load"""
        await self.browser.goto(url, waitUntil=wait_until)
        
    async def go_back(self):
        """Go back in history"""
        await self.browser.goBack()
        
    async def go_forward(self):
        """Go forward in history"""
        await self.browser.goForward()
        
    async def refresh(self):
        """Reload current page"""
        await self.browser.reload()
```

### Strategy 2: Link-Based Navigation
```python
class LinkNavigator:
    """Navigate by clicking links"""
    
    async def click_link_by_text(self, text: str):
        """Click link containing specific text"""
        selector = f"a:contains('{text}')"
        link = await self.browser.$(selector)
        if link:
            await link.click()
            await self.browser.waitForNavigation()
            
    async def click_link_by_xpath(self, xpath: str):
        """Click link by XPath"""
        link = await self.browser.$x(xpath)
        if link:
            await link[0].click()
            
    async def find_all_links(self) -> List[str]:
        """Extract all link URLs"""
        return await self.browser.evaluate("""
            () => Array.from(document.querySelectorAll('a'))
                       .map(a => a.href)
        """)
```

### Strategy 3: Search-Based Navigation
```python
class SearchNavigator:
    """Navigate through search interfaces"""
    
    async def perform_search(self, query: str):
        """Perform search and navigate to results"""
        # Find search box
        search_input = await self.browser.$('input[type="search"]')
        
        # Type query
        await search_input.type(query)
        
        # Submit search (enter or button)
        await search_input.press('Enter')
        
        # Wait for results
        await self.browser.waitForSelector('.search-results')
        
    async def navigate_to_result(self, index: int):
        """Click on specific search result"""
        results = await self.browser.$$('.search-result')
        if index < len(results):
            await results[index].click()
```

## DOM Interaction Patterns

### Pattern 1: Element Selection
```python
class ElementSelector:
    """Select and interact with page elements"""
    
    async def select_by_id(self, element_id: str):
        """Select element by ID"""
        return await self.browser.$(`#${element_id}`)
        
    async def select_by_class(self, class_name: str):
        """Select element by class"""
        return await self.browser.$$f'.{class_name}')
        
    async def select_by_attribute(self, attr: str, value: str):
        """Select element by attribute"""
        return await self.browser.$$f'[{attr}="{value}"]')
        
    async def select_by_xpath(self, xpath: str):
        """Select element by XPath"""
        return await self.browser.$x(xpath)
        
    async def select_by_text(self, text: str, selector: str = "button"):
        """Select element containing text"""
        return await self.browser.$x(
            f"//{selector}[contains(text(), '{text}')]"
        )
```

### Pattern 2: Form Interaction
```python
class FormInteractor:
    """Interact with form elements"""
    
    async def fill_text_input(self, name: str, value: str):
        """Fill text input field"""
        input_field = await self.browser.$f'input[name="{name}"]')
        await input_field.click()
        await input_field.triple_click()  # Clear existing text
        await input_field.type(value)
        
    async def select_dropdown(self, name: str, value: str):
        """Select option from dropdown"""
        select = await self.browser.$f'select[name="{name}"]')
        await select.select(value)
        
    async def check_checkbox(self, name: str):
        """Check a checkbox"""
        checkbox = await self.browser.$f'input[name="{name}"][type="checkbox"]')
        is_checked = await checkbox.evaluate('el => el.checked')
        if not is_checked:
            await checkbox.click()
            
    async def submit_form(self, form_id: str = None):
        """Submit form"""
        if form_id:
            form = await self.browser.$f'#{form_id}')
            await form.evaluate('form => form.submit()')
        else:
            # Find and click submit button
            submit_btn = await self.browser.$('button[type="submit"]')
            if submit_btn:
                await submit_btn.click()
```

### Pattern 3: Dynamic Content Handling
```python
class DynamicContentHandler:
    """Handle dynamically loaded content"""
    
    async def wait_for_element(self, selector: str, timeout: int = 30000):
        """Wait for element to appear"""
        try:
            await self.browser.waitForSelector(selector, timeout=timeout)
            return True
        except TimeoutError:
            return False
            
    async def wait_for_navigation(self):
        """Wait for page navigation to complete"""
        await self.browser.waitForNavigation()
        
    async def scroll_to_load(self, max_scrolls: int = 5):
        """Scroll to load infinite scroll content"""
        for _ in range(max_scrolls):
            # Scroll to bottom
            await self.browser.evaluate(
                'window.scrollBy(0, window.innerHeight)'
            )
            # Wait for new content
            await self.browser.waitForFunction(
                'document.querySelectorAll(".item").length > previousCount',
                timeout=5000
            )
            
    async def wait_for_ajax(self, timeout: int = 5000):
        """Wait for AJAX requests to complete"""
        await self.browser.waitForFunction(
            '() => window.XMLHttpRequest.activeRequests === 0',
            timeout=timeout
        )
```

## Data Extraction Techniques

### Technique 1: Structured Data Extraction
```python
class StructuredExtractor:
    """Extract structured data from HTML"""
    
    async def extract_table_data(self, table_selector: str) -> List[Dict]:
        """Extract data from HTML table"""
        return await self.browser.evaluate(f"""
            () => {{
                const table = document.querySelector('{table_selector}');
                const headers = Array.from(table.querySelectorAll('th'))
                                     .map(th => th.textContent.trim());
                const rows = Array.from(table.querySelectorAll('tbody tr'))
                                 .map(tr => {{
                    const cells = Array.from(tr.querySelectorAll('td'))
                                      .map(td => td.textContent.trim());
                    return Object.fromEntries(
                        headers.map((h, i) => [h, cells[i]])
                    );
                }});
                return rows;
            }}
        """)
        
    async def extract_list_items(self, item_selector: str) -> List[str]:
        """Extract list of items"""
        return await self.browser.evaluate(f"""
            () => Array.from(document.querySelectorAll('{item_selector}'))
                       .map(el => el.textContent.trim())
        """)
        
    async def extract_key_value_pairs(self, pairs_selector: str) -> Dict:
        """Extract key-value pairs"""
        return await self.browser.evaluate(f"""
            () => {{
                const pairs = {{}};
                document.querySelectorAll('{pairs_selector}').forEach(el => {{
                    const key = el.querySelector('.key').textContent.trim();
                    const value = el.querySelector('.value').textContent.trim();
                    pairs[key] = value;
                }});
                return pairs;
            }}
        """)
```

### Technique 2: Semantic Extraction
```python
class SemanticExtractor:
    """Extract based on semantic meaning"""
    
    async def extract_product_info(self) -> Dict:
        """Extract product information from e-commerce page"""
        return await self.browser.evaluate("""
            () => ({
                name: document.querySelector('h1[itemprop="name"]')?.textContent?.trim(),
                price: document.querySelector('[itemprop="price"]')?.textContent?.trim(),
                rating: parseFloat(
                    document.querySelector('[itemprop="ratingValue"]')?.textContent
                ),
                reviews: document.querySelectorAll('[itemprop="review"]').length,
                description: document.querySelector('[itemprop="description"]')?.textContent?.trim(),
                availability: document.querySelector('[itemprop="availability"]')?.getAttribute('href')
            })
        """)
        
    async def extract_article_content(self) -> Dict:
        """Extract article/blog post content"""
        return await self.browser.evaluate("""
            () => ({
                title: document.querySelector('article h1')?.textContent?.trim(),
                author: document.querySelector('[rel="author"]')?.textContent?.trim(),
                date: document.querySelector('time')?.getAttribute('datetime'),
                content: document.querySelector('article')?.textContent?.trim(),
                tags: Array.from(document.querySelectorAll('[rel="tag"]'))
                           .map(a => a.textContent.trim())
            })
        """)
```

## Handling Dynamic Content

### Challenge 1: JavaScript-Rendered Content
```python
# PROBLEM: Content loaded by JavaScript after page loads
# SOLUTION: Wait for content to render before extraction

class JavaScriptAwaitStrategy:
    
    async def handle_spa_content(self, selector: str, timeout: int = 30000):
        """Handle Single Page Application content loading"""
        # Wait for initial render
        await self.browser.waitForSelector(selector, timeout=timeout)
        
        # Wait for data to load
        await self.browser.waitForFunction("""
            () => {
                const content = document.querySelector('{selector}');
                return content && content.textContent.length > 0;
            }
        """, timeout=timeout)
        
        # Return extracted content
        return await self.browser.evaluate(f"""
            () => document.querySelector('{selector}').textContent
        """)
```

### Challenge 2: Pagination and Infinite Scroll
```python
class PaginationHandler:
    """Handle paginated and infinite scroll content"""
    
    async def handle_pagination(self, next_button_selector: str):
        """Navigate through paginated results"""
        all_data = []
        
        while True:
            # Extract current page data
            page_data = await self.extract_page_data()
            all_data.extend(page_data)
            
            # Check for next button
            next_button = await self.browser.$(next_button_selector)
            if not next_button:
                break
                
            # Click next
            await next_button.click()
            await self.browser.waitForNavigation()
            
        return all_data
        
    async def handle_infinite_scroll(self, item_selector: str, max_items: int = None):
        """Handle infinite scroll by scrolling and extracting"""
        all_items = []
        last_height = 0
        
        while True:
            # Extract current items
            items = await self.browser.evaluate(f"""
                () => Array.from(document.querySelectorAll('{item_selector}'))
                           .map(el => el.textContent.trim())
            """)
            all_items.extend(items)
            
            if max_items and len(all_items) >= max_items:
                break
                
            # Scroll down
            new_height = await self.browser.evaluate(
                'document.documentElement.scrollHeight'
            )
            
            if new_height == last_height:
                break  # No more content
                
            last_height = new_height
            await self.browser.evaluate(
                'window.scrollTo(0, document.documentElement.scrollHeight)'
            )
            
            # Wait for new content
            await self.browser.waitForTimeout(1000)
            
        return all_items[:max_items] if max_items else all_items
```

## Web Agent Architecture

### High-Level Design
```
┌──────────────────────────────────────────────────┐
│          Web Agent System                         │
├──────────────────────────────────────────────────┤
│                                                   │
│  ┌──────────────────────────────────────────┐   │
│  │       Agent Planner                      │   │
│  │  - Parse task                            │   │
│  │  - Create action sequence                │   │
│  │  - Handle failures                       │   │
│  └──────────────────────────────────────────┘   │
│       │                              ▲           │
│       │ Actions                      │ State     │
│       ▼                              │           │
│  ┌──────────────────────────────────────────┐   │
│  │       Browser Controller                 │   │
│  │  - Navigation                            │   │
│  │  - Interaction                           │   │
│  │  - Extraction                            │   │
│  └──────────────────────────────────────────┘   │
│       │                              ▲           │
│       │ Commands                     │ DOM/Data  │
│       ▼                              │           │
│  ┌──────────────────────────────────────────┐   │
│  │       Headless Browser                   │   │
│  │  - Chrome/Firefox                        │   │
│  │  - JavaScript Engine                     │   │
│  │  - Network Stack                         │   │
│  └──────────────────────────────────────────┘   │
│       │                              ▲           │
│       │ HTTP                         │ Responses │
│       ▼                              │           │
│  ┌──────────────────────────────────────────┐   │
│  │       Target Website                     │   │
│  └──────────────────────────────────────────┘   │
│                                                   │
└──────────────────────────────────────────────────┘
```

### Core Agent Implementation
```python
class WebAgent:
    """Main web agent class"""
    
    def __init__(self, browser_config: Dict):
        self.browser = None
        self.navigator = URLNavigator(self.browser)
        self.selector = ElementSelector(self.browser)
        self.form = FormInteractor(self.browser)
        self.dynamic = DynamicContentHandler(self.browser)
        self.extractor = SemanticExtractor(self.browser)
        
    async def execute_task(self, task: str) -> Dict:
        """Execute high-level task"""
        
        # Parse task into steps
        steps = await self.parse_task(task)
        
        # Execute steps
        results = []
        for step in steps:
            result = await self.execute_step(step)
            results.append(result)
            
        return {
            'task': task,
            'steps_executed': len(results),
            'results': results,
            'final_result': results[-1] if results else None
        }
        
    async def execute_step(self, step: Dict) -> Dict:
        """Execute single action step"""
        
        action_type = step['type']
        
        if action_type == 'navigate':
            await self.navigator.goto(step['url'])
        elif action_type == 'click':
            element = await self.selector.select_by_text(step['text'])
            await element.click()
        elif action_type == 'fill':
            await self.form.fill_text_input(step['field'], step['value'])
        elif action_type == 'extract':
            return await self.extractor.extract_key_value_pairs(step['selector'])
        elif action_type == 'wait':
            await self.dynamic.wait_for_element(step['selector'])
            
        return {'status': 'success', 'action': action_type}
```

## Performance and Reliability

### Reliability Patterns

```python
class ReliableWebAgent(WebAgent):
    """Web agent with failure recovery"""
    
    async def execute_with_retry(self, action_fn, max_retries: int = 3):
        """Execute action with retry logic"""
        
        for attempt in range(max_retries):
            try:
                return await action_fn()
            except Exception as e:
                if attempt < max_retries - 1:
                    # Wait before retry
                    await self.browser.waitForTimeout(1000 * (attempt + 1))
                else:
                    raise
                    
    async def handle_popup(self):
        """Handle browser popups"""
        try:
            close_btn = await self.browser.$('.popup-close, .modal-close')
            if close_btn:
                await close_btn.click()
        except:
            pass
            
    async def handle_captcha(self):
        """Detect and handle CAPTCHA challenges"""
        
        try:
            captcha = await self.browser.$('[role="img"][aria-label*="captcha"]')
            if captcha:
                raise Exception("CAPTCHA detected - manual intervention required")
        except:
            pass
```

## Key Takeaways

### Design Principles
✓ **Clear Task Decomposition**: Break complex tasks into atomic steps
✓ **Explicit Selectors**: Use specific, stable element selectors
✓ **Defensive Waits**: Wait for elements before interacting
✓ **Error Recovery**: Plan for network failures and DOM changes
✓ **Data Validation**: Verify extracted data before processing

### Best Practices
1. Use CSS selectors over XPath when possible (faster)
2. Wait for navigation/content before extracting
3. Handle popups, modals, and overlays proactively
4. Implement exponential backoff for retries
5. Log all actions for debugging

### Common Pitfalls
❌ Not waiting for dynamic content
❌ Using fragile selectors that break with page updates
❌ No error handling for network issues
❌ Not handling JavaScript-rendered content
❌ Extracting before DOM is stable

---

**Module 7 Complete** | Web Agent Design covers autonomous web navigation and interaction patterns.
