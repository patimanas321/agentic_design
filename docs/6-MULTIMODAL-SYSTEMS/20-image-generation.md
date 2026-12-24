# Module 6.3: 🎨 MuLan - Multi-Object Image Generation

---

## 🎯 What is MuLan?

MuLan (Multi-Object Language Agent Navigation) is a system for generating images containing multiple objects based on text descriptions. It goes beyond simple "describe an image" to "generate an image matching complex specifications".

Traditional image generation models like DALL-E work well for simple prompts but struggle with complex requirements like "5 people sitting around a table, with 3 red chairs and 2 blue chairs, coffee cups on the table, window in background, afternoon lighting".

MuLan decomposes complex generation tasks into staged processes to generate images matching detailed specifications.

---

## ⚠️ Multi-Object Generation Challenges

**Object Consistency**: Generated objects should maintain internal consistency (all people look realistic, not morphing).

**Spatial Relationships**: Objects should be positioned correctly (people sitting IN chairs, not floating).

**Multiple Constraints**: Meeting many requirements simultaneously (5 people AND 3 red chairs AND afternoon lighting).

**Attribute Binding**: Correctly assigning attributes to objects (this person is wearing red, that one blue).

---

## 🏗️ MuLan Architecture

MuLan uses a planning and execution approach:

**Planning Phase**: Break down complex requirements into simpler sub-tasks.

**Execution Phase**: Generate images for each sub-task, then compose them.

**Refinement Phase**: Check if the result matches requirements, adjust if needed.

```python
from autogen import AssistantAgent, GroupChat, GroupChatManager

# MuLan image generation with multi-agent coordination using MAF
class MuLanGeneratorMAF:
    def __init__(self):
        # Planner decomposes complex descriptions
        self.planner = AssistantAgent(
            name="Planner",
            llm_config={"model": "gpt-4", "api_key": "YOUR_API_KEY"},
            system_message="Break complex image descriptions into sub-tasks."
        )
        
        # Generator creates images for each sub-task
        self.generator = AssistantAgent(
            name="Generator",
            llm_config={"model": "gpt-4", "api_key": "YOUR_API_KEY"},
            system_message="Generate images based on detailed prompts."
        )
        
        # Evaluator scores quality and identifies issues
        self.evaluator = AssistantAgent(
            name="Evaluator",
            llm_config={"model": "gpt-4-vision", "api_key": "YOUR_API_KEY"},
            system_message="Evaluate generated images and provide feedback for refinement."
        )
    
    def generate_complex_image(self, description: str, max_iterations: int = 3):
        # Create GroupChat for coordinated generation
        groupchat = GroupChat(
            agents=[self.planner, self.generator, self.evaluator],
            messages=[],
            max_round=max_iterations * 2,
        )
        
        manager = GroupChatManager(groupchat=groupchat, llm_config={"model": "gpt-4"})
        
        # Start generation process - all agents' chat_messages track progress
        self.planner.initiate_chat(
            manager,
            message=f"Description: {description}\n\nPlan decomposition and generate iteratively."
        )
        
        return {
            "planning_history": self.planner.chat_messages,
            "generation_history": self.generator.chat_messages,
            "evaluation_history": self.evaluator.chat_messages,
            "final_image_desc": self.evaluator.chat_messages[-1]['content'] if self.evaluator.chat_messages else None
        }

# Example
mulan = MuLanGeneratorMAF()
result = mulan.generate_complex_image("A family dinner table with 5 people, natural lighting from window")
```

---

## 🧩 Progressive Generation Strategy

Rather than trying to generate everything at once, build up gradually:

```python
class ProgressiveGeneration:
    def generate_progressively(self, description):
        """Build image layer by layer"""
        
        # Layer 1: Background
        bg_prompt = extract_background(description)
        image = self.generator.generate(bg_prompt)
        
        # Layer 2: Large objects (furniture, structures)
        large_objects = extract_large_objects(description)
        for obj in large_objects:
            # Generate object separately
            obj_image = self.generator.generate(f"isolated {obj}")
            # Composite onto existing image
            image = self.composite_onto(image, obj_image, obj)
        
        # Layer 3: Small objects (cups, details)
        small_objects = extract_small_objects(description)
        for obj in small_objects:
            obj_image = self.generator.generate(f"isolated {obj}")
            image = self.composite_onto(image, obj_image, obj)
        
        # Layer 4: People
        people = extract_people_description(description)
        for person in people:
            person_image = self.generator.generate(person)
            image = self.composite_onto(image, person_image, person)
        
        return image
```

---

## 🎯 Evaluation and Feedback

Checking if generated image matches requirements:

```python
class ImageEvaluator:
    def __init__(self, vlm):
        self.vlm = vlm  # Vision-language model
    
    def evaluate(self, image, description):
        """Check if image matches description"""
        
        # Ask VLM to verify each requirement
        requirements = parse_requirements(description)
        
        matches = 0
        for requirement in requirements:
            question = f"Does this image have {requirement}?"
            answer = self.vlm.answer_question(image, question)
            
            if "yes" in answer.lower():
                matches += 1
        
        accuracy = matches / len(requirements)
        return accuracy
    
    def identify_issues(self, image, description):
        """Identify what's wrong"""
        
        issues = []
        requirements = parse_requirements(description)
        
        for requirement in requirements:
            question = f"Is {requirement} present in this image?"
            answer = self.vlm.answer_question(image, question)
            
            if "no" in answer.lower():
                issues.append(f"Missing: {requirement}")
        
        return issues
```

---

## 🎯 Key Takeaways

✅ **MuLan generates images** with multiple objects and complex requirements

✅ **Decomposes complex generation** into simpler sub-tasks

✅ **Progressive generation** builds image layer by layer

✅ **Evaluation** ensures generated image matches specification

✅ **Refinement** improves imperfect results

✅ **Combines text-to-image** with planning and composition
