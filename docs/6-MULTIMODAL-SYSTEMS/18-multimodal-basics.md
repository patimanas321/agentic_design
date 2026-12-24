# Module 6.1: Multimodal Basics

## What are Vision-Language Models?

Vision-Language Models (VLMs) are neural networks trained on massive datasets of images paired with text descriptions. They can understand images and answer questions about them, generate descriptions, and reason about visual content.

Unlike traditional computer vision which extracts low-level features (edges, objects), VLMs understand high-level semantics. They know that a certain object is a "dog", a certain scene is "a person working at a desk", a certain emotion is "happy".

## Key Capabilities

**Image Understanding**: Analyze images and answer questions

**Visual Grounding**: Connect visual elements to language. "Where is the person?" "What is the dog eating?"

**Image Captioning**: Generate natural language descriptions of images

**Visual Reasoning**: Answer complex questions requiring multi-step logic about images

**Image Comparison**: Compare images and identify differences

```python
class VLM:
    def __init__(self):
        self.model = load_pretrained_vlm()
    
    def answer_question(self, image, question):
        """Answer question about image"""
        # Examples:
        # Q: "What's the main object in this image?"
        # A: "A cat sitting on a chair"
        
        answer = self.model.vqa(image, question)
        return answer
    
    def caption_image(self, image):
        """Generate description of image"""
        
        caption = self.model.generate_caption(image)
        return caption
    
    def locate_object(self, image, description):
        """Find object in image matching description"""
        # Description: "red button"
        # Returns: bounding box coordinates
        
        bbox = self.model.grounding(image, description)
        return bbox
    
    def compare_images(self, image1, image2):
        """Identify differences between images"""
        
        differences = self.model.compare(image1, image2)
        return differences
```

## Applications in Agents

VLMs enable agents to:

**Perceive Complex Environments**: Robots and agents can understand their surroundings without predefined recognition systems.

**Interact with Interfaces**: Web agents understand buttons and forms by what they look like, not by HTML parsing.

**Adapt to New Contexts**: An agent can operate in a new visual domain without retraining.

**Explain Reasoning**: "I clicked this button because it's labeled 'Search' and it's in the top-right corner."

## Training vs. Using VLMs

You don't typically train VLMs from scratch—they're enormous and require massive datasets. Instead, you use pre-trained models from organizations like OpenAI (GPT-4V), Google (Gemini), Meta (Llama), etc.

**Fine-tuning**: Adapt a pre-trained VLM to your domain with task-specific examples.

**Prompting**: Use zero-shot or few-shot prompting to guide the VLM toward desired behavior.

```python
def use_pretrained_vlm():
    # Load a pre-trained model
    from transformers import AutoModel, AutoProcessor
    
    model_name = "openai/clip-vit-base-patch32"
    model = AutoModel.from_pretrained(model_name)
    processor = AutoProcessor.from_pretrained(model_name)
    
    # Use for inference
    image = load_image("example.jpg")
    text = "a photo of a cat"
    
    inputs = processor(text, image, return_tensors="pt")
    outputs = model(**inputs)
    
    return outputs.logits_per_image
```

## Limitations

**Hallucination**: VLMs can confidently describe things that aren't in the image.

**Small Objects**: Performance degrades on tiny or obscured objects.

**Specialized Domains**: General VLMs may struggle in highly specialized domains (medical imaging, satellite photos).

**Reasoning Depth**: VLMs work best for straightforward visual understanding, not deep multi-step reasoning.

```python
def handle_vlm_limitations():
    # Hallucination: Cross-verify important facts
    answer1 = vlm.answer_question(image, "What color is the car?")
    answer2 = vlm.answer_question(image, "Describe the car's appearance")
    
    if "blue" in answer1 and "blue" in answer2:
        # Confident
        color = "blue"
    else:
        # Uncertain, ask human
        color = ask_human()
    
    # Small objects: Use image region
    region = extract_region(image, coordinates=(x1, y1, x2, y2))
    answer = vlm.answer_question(region, "What is this object?")
    
    # Specialized domains: Use domain-specific models
    if domain == "medical":
        model = load_medical_vision_model()
    else:
        model = load_general_vlm()
```

## Key Takeaways

- VLMs combine vision and language understanding
- Capabilities include QA, captioning, grounding, reasoning, comparison
- Enable agents to perceive complex visual environments
- Pre-trained models are available; fine-tuning adapts them
- Limitations include hallucination, small objects, domain specificity
- Grounding in real data reduces hallucination risks

## See Also

- Module 5.4: Multimodal Web - Applying to web navigation
- Module 6.2: Google ADK - Toolkit for multimodal agents
- Module 6.3: Image Generation - Reverse capability (text → image)
