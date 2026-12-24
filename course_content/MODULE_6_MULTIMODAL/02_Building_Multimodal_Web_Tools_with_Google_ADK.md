# Building Multimodal Web Tools with Google ADK

**Source**: Building Multimodal Web Tools with Google ADK.pdf

## 🎯 Key Concepts

1. Understand fallback mechanisms for element interaction and discover
future directions in vision-based and accessibility tree parsing for robust web agents.
2. However, a
browser alone does not make an agent.
3. The agent needs "eyes" to see the page and "hands" to interact with it.
4. If the LLM hallucinates an ID that does
not exist, we return an error string that allows the agent to self-correct.
5. If this fails (for example, due to dynamic page shifts), we catch the exception and fall through
to the next strategy.
6. py )
Lines 4–5: If the task is already marked as complete (session_done), we short-circuit and return a terminal
payload to stop the agent from looping.
7. If the agent keeps observing without acting, other parts of the
system use this streak to suggest an action.
8. Limitations and improvements
The approach we just implemented, using JavaScript to extract the DOM, calculating bounding boxes, and drawing
numeric labels on a screenshot, is heavily inspired by early multimodal frameworks like WebVoyager.
9. DOM dependency: The agent is entirely blind to elements that do not exist cleanly in the standard DOM tree.
10. , OmniParser): Instead of injecting JS into the page, frameworks like OmniParser treat
the raw screenshot as the only source of truth.
11. Accessibility tree (A11y) parsing: Rather than parsing the raw HTML DOM (which is often cluttered with <div>
Ask
wrappers and styling artifacts), modern agents parse the browser's accessibility tree.
12. py provides the critical capabilities needed for a multimodal agent.

## 📌 Interview Prep Summary

1. This ensures we do
not try to draw shapes outside the bounds of the viewport, which would cause errors.
2. ensure_page()
3 el = _lookup_element(element_id)
4 if not el:
5 return f"click_element failed: unknown element_id {element_id}.
3. If the LLM hallucinates an ID that does
not exist, we return an error string that allows the agent to self-correct.
4. We only proceed with the selector if Playwright confirms it resolves to a unique, visible element on the
page.
5. capture_multimodal_observation fetches the DOM elements, gets the screenshot, and asks a VLM to
provide a high-level visual understanding of the page.
6. Ace 1Ediatsoyrnc def capture_multimodal_observation(
2 vlm_prompt: str = "Describe the page goal, key UI regions, and best next actions using visible clues
3 ) -> str:
4 if getattr(RUNTIME, "session_done", False):
5 return json.
7. Limitations and improvements
The approach we just implemented, using JavaScript to extract the DOM, calculating bounding boxes, and drawing
numeric labels on a screenshot, is heavily inspired by early multimodal frameworks like WebVoyager.
8. This can obscure important text or
icons, which can confuse the VLM.
9. This
solves the <canvas> and iframe blindness completely.
10. The accessibility tree
provides a sanitized, highly semantic representation of the UI, exactly as a screen reader would see it, which
drastically reduces noise.
11. py provides the critical capabilities needed for a multimodal agent.

## 💡 Examples & Applications

1. Executing actions: Translating a tool call like click_element("5") into physical coordinates or CSS-selector
clicks.
2. coordinates) used when clicking an element.
3. Describe the structure of a fused multimodal observation.
4. We must label
candidate elements (links, buttons, and inputs) with IDs like [0], [1], [2].
5. Under the hood, a function called _collect_dom_elements uses JavaScript to find all visible, interactive DOM nodes
and calculate their x, y, width, and height.
6. Ask
Lines 14–22: We calculate the bottom-right coordinates (x2, y2) and apply clipping logic.
7. This ensures we do
not try to draw shapes outside the bounds of the viewport, which would cause errors.
8. Grounding actions with element IDs
Now that the LLM can see elements with labels like [5], it will call tools like click_element(element_id="5").
9. Because we saved all the element data in RUNTIME.
10. Lines 7–8: We attempt to build a stable CSS selector for the element (for example, using data-testid or aria-
label).

## 🔗 Related Topics

- Architecture and design patterns
- System implementation strategies
- Performance optimization
- Scalability considerations
- Best practices and guidelines
