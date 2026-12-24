# Module 6.1: 🧠 Multimodal Basics

---

## 🎯 What are Vision-Language Models?

Vision-Language Models (VLMs) are neural networks trained on massive datasets of images paired with text descriptions. They can understand images and answer questions about them, generate descriptions, and reason about visual content.

Unlike traditional computer vision which extracts low-level features (edges, objects), VLMs understand high-level semantics. They know that a certain object is a "dog", a certain scene is "a person working at a desk", a certain emotion is "happy".

---

## 🎯 Key Capabilities

**Image Understanding**: Analyze images and answer questions

**Visual Grounding**: Connect visual elements to language. "Where is the person?" "What is the dog eating?"

**Image Captioning**: Generate natural language descriptions of images

**Visual Reasoning**: Answer complex questions requiring multi-step logic about images

**Image Comparison**: Compare images and identify differences

```python
from autogen import AssistantAgent, ConversableAgent

# Vision-Language Model agent using MAF
class VLMAgentMAF:
    def __init__(self):
        self.vlm_agent = AssistantAgent(
            name="VisionAnalyzer",
            llm_config={"model": "gpt-4-vision", "api_key": "YOUR_API_KEY"},
            system_message="You are a vision-language model expert. Answer questions about images, generate captions, locate objects, compare images."
        )
    
    def answer_question(self, image_desc: str, question: str):
        # Answer question about image via chat_messages
        self.vlm_agent.receive_message({
            "role": "user",
            "content": f"Image: {image_desc}\n\nQuestion: {question}"
        })
        return self.vlm_agent.chat_messages[-1]['content'] if self.vlm_agent.chat_messages else "Analyzed"
    
    def caption_image(self, image_desc: str):
        # Generate description of image
        self.vlm_agent.receive_message({
            "role": "user",
            "content": f"Image: {image_desc}\n\nGenerate a natural language caption for this image."
        })
        return self.vlm_agent.chat_messages[-1]['content'] if self.vlm_agent.chat_messages else "No caption"
    
    def locate_object(self, image_desc: str, object_description: str):
        # Find object in image
        self.vlm_agent.receive_message({
            "role": "user",
            "content": f"Image: {image_desc}\n\nLocate this: {object_description}. Return coordinates."
        })
        return self.vlm_agent.chat_messages[-1]['content'] if self.vlm_agent.chat_messages else "Not found"
    
    def compare_images(self, image1_desc: str, image2_desc: str):
        # Identify differences between images
        self.vlm_agent.receive_message({
            "role": "user",
            "content": f"Image 1: {image1_desc}\nImage 2: {image2_desc}\n\nWhat are the differences?"
        })
        return self.vlm_agent.chat_messages[-1]['content'] if self.vlm_agent.chat_messages else "No differences found"

# Example usage
vlm = VLMAgentMAF()
answer = vlm.answer_question("Photo of a cat on a chair", "What's the main object?")
caption = vlm.caption_image("Image of a person working at desk")
location = vlm.locate_object("Room with furniture", "Where is the red button?")
diffs = vlm.compare_images("Original image", "Modified image")
```

---

## 🎯 Applications in Agents

VLMs enable agents to:

**Perceive Complex Environments**: Robots and agents can understand their surroundings without predefined recognition systems.

**Interact with Interfaces**: Web agents understand buttons and forms by what they look like, not by HTML parsing.

**Adapt to New Contexts**: An agent can operate in a new visual domain without retraining.

**Explain Reasoning**: "I clicked this button because it's labeled 'Search' and it's in the top-right corner."

---

## ⚖️ Training vs. Using VLMs

You don't typically train VLMs from scratch—they're enormous and require massive datasets. Instead, you use pre-trained models from organizations like OpenAI (GPT-4V), Google (Gemini), Meta (Llama), etc.

**Fine-tuning**: Adapt a pre-trained VLM to your domain with task-specific examples.

**Prompting**: Use zero-shot or few-shot prompting to guide the VLM toward desired behavior.

```python
from autogen import AssistantAgent, UserProxyAgent, GroupChat, GroupChatManager

# Using pretrained VLM with MAF
class PretrainedVLMMAF:
    def __init__(self):
        self.vl_model = AssistantAgent(
            name="PretrainedVLM",
            llm_config={"model": "gpt-4-vision", "api_key": "YOUR_API_KEY"},
            system_message="You are using a pretrained vision-language model for image understanding."
        )
    
    def load_and_use_model(self, task_desc: str, image_desc: str):
        # Load model and perform inference via agent reasoning
        self.vl_model.receive_message({
            "role": "user",
            "content": f"Task: {task_desc}\nImage: {image_desc}\nProvide analysis."
        })
        return self.vl_model.chat_messages[-1]['content'] if self.vl_model.chat_messages else "Analysis complete"

# Example
vlm = PretrainedVLMMAF()
result = vlm.load_and_use_model("VQA", "Image: cat on chair")
```

---

## 🎯 Limitations

**Hallucination**: VLMs can confidently describe things that aren't in the image.

**Small Objects**: Performance degrades on tiny or obscured objects.

**Specialized Domains**: General VLMs may struggle in highly specialized domains (medical imaging, satellite photos).

**Reasoning Depth**: VLMs work best for straightforward visual understanding, not deep multi-step reasoning.

```python
from autogen import AssistantAgent, UserProxyAgent, GroupChat, GroupChatManager

# Handling VLM limitations with MAF
class VLMLimitationHandler:
    def __init__(self):
        self.hallucination_checker = AssistantAgent(
            name="HallucinationChecker",
            llm_config={"model": "gpt-4-vision", "api_key": "YOUR_API_KEY"},
            system_message="Cross-verify VLM answers to detect hallucinations."
        )
        
        self.domain_specialist = AssistantAgent(
            name="DomainSpecialist",
            llm_config={"model": "gpt-4", "api_key": "YOUR_API_KEY"},
            system_message="Handle specialized domains where general VLMs fail."
        )
    
    def handle_hallucination(self, answer1: str, answer2: str):
        # Cross-verify answers via GroupChat
        groupchat = GroupChat(
            agents=[self.hallucination_checker],
            messages=[],
            max_round=2,
        )
        manager = GroupChatManager(groupchat=groupchat, llm_config={"model": "gpt-4"})
        
        self.hallucination_checker.initiate_chat(
            manager,
            message=f"Answer 1: {answer1}\nAnswer 2: {answer2}\nAre these consistent or is there hallucination?"
        )
        
        return self.hallucination_checker.chat_messages[-1]['content'] if self.hallucination_checker.chat_messages else "Unknown"
    
    def handle_specialized_domain(self, domain: str, image_desc: str, query: str):
        # Route to domain-specific handling
        self.domain_specialist.receive_message({
            "role": "user",
            "content": f"Domain: {domain}\nImage: {image_desc}\nQuery: {query}\nUse domain knowledge."
        })
        return self.domain_specialist.chat_messages[-1]['content'] if self.domain_specialist.chat_messages else "No answer"

# Example: Detect hallucinations
handler = VLMLimitationHandler()
answer1 = "The car is blue"
answer2 = "The vehicle appears blue"
consistency = handler.handle_hallucination(answer1, answer2)

# Handle medical imaging
medical_answer = handler.handle_specialized_domain("medical", "X-ray image", "Identify abnormalities")
```

---

## 🎯 Key Takeaways

✅ **VLMs combine vision and language** understanding

✅ **Capabilities** include QA, captioning, grounding, reasoning, comparison

✅ **Enable agents** to perceive complex visual environments

✅ **Pre-trained models** are available; fine-tuning adapts them

✅ **Limitations** include hallucination, small objects, domain specificity

✅ **Grounding in real data** reduces hallucination risks
