# Module 6.3: MuLan - Multi-Object Image Generation

## What is MuLan?

MuLan (Multi-Object Language Agent Navigation) is a system for generating images containing multiple objects based on text descriptions. It goes beyond simple "describe an image" to "generate an image matching complex specifications".

Traditional image generation models like DALL-E work well for simple prompts but struggle with complex requirements like "5 people sitting around a table, with 3 red chairs and 2 blue chairs, coffee cups on the table, window in background, afternoon lighting".

MuLan decomposes complex generation tasks into staged processes to generate images matching detailed specifications.

## Multi-Object Generation Challenges

**Object Consistency**: Generated objects should maintain internal consistency (all people look realistic, not morphing).

**Spatial Relationships**: Objects should be positioned correctly (people sitting IN chairs, not floating).

**Multiple Constraints**: Meeting many requirements simultaneously (5 people AND 3 red chairs AND afternoon lighting).

**Attribute Binding**: Correctly assigning attributes to objects (this person is wearing red, that one blue).

## MuLan Architecture

MuLan uses a planning and execution approach:

**Planning Phase**: Break down complex requirements into simpler sub-tasks.

**Execution Phase**: Generate images for each sub-task, then compose them.

**Refinement Phase**: Check if the result matches requirements, adjust if needed.

```python
class MuLan:
    def __init__(self, text_to_image_model):
        self.generator = text_to_image_model
        self.planner = PlanningAgent()
        self.evaluator = EvaluationAgent()
    
    def generate_complex_image(self, description):
        """Generate image from complex description"""
        
        # Phase 1: Plan decomposition
        plan = self.planner.create_plan(description)
        # Example plan:
        # 1. Generate background (window, afternoon lighting)
        # 2. Generate furniture (table with place settings)
        # 3. Generate people (5 people in natural poses)
        # 4. Compose all elements
        
        # Phase 2: Execute plan
        sub_images = []
        for step in plan:
            sub_image = self.generator.generate(step.description)
            sub_images.append(sub_image)
        
        # Phase 3: Compose
        composite = self.compose_images(sub_images, plan)
        
        # Phase 4: Evaluate
        quality = self.evaluator.evaluate(composite, description)
        
        if quality < threshold:
            # Refine and retry
            composite = self.refine(composite, description)
        
        return composite
    
    def compose_images(self, images, plan):
        """Composite multiple generated images"""
        
        # Use layout information from plan to position images
        canvas = create_canvas()
        
        for image, step in zip(images, plan):
            position = step.position  # Where this element goes
            canvas.place(image, position)
        
        return canvas.render()
    
    def refine(self, image, description):
        """Refine an imperfect generation"""
        
        # Identify issues
        issues = self.evaluator.identify_issues(image, description)
        
        # Generate correction prompts
        corrections = []
        for issue in issues:
            correction_prompt = f"Fix: {issue} in this image"
            corrections.append(correction_prompt)
        
        # Apply corrections iteratively
        refined = image
        for correction in corrections:
            refined = self.generator.inpaint(refined, correction)
        
        return refined
```

## Progressive Generation Strategy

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

## Evaluation and Feedback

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

## Key Takeaways

- MuLan generates images with multiple objects and complex requirements
- Decomposes complex generation into simpler sub-tasks
- Progressive generation builds image layer by layer
- Evaluation ensures generated image matches specification
- Refinement improves imperfect results
- Combines text-to-image with planning and composition

## See Also

- Module 6.1: Multimodal Basics - Vision-language models
- Module 6.4: VLM Feedback - Using feedback for improvement
- Module 1.4: Orchestration Patterns - Decomposition strategies
