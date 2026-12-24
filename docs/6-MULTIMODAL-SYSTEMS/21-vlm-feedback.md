# Module 6.4: 🔄 VLM Feedback Loops

---

## 🎯 Using VLMs for Feedback and Improvement

Vision-language models can evaluate images and provide feedback for improvement. This enables iterative refinement of generated content.

---

## 🎯 Feedback-Driven Image Generation

```python
from autogen import AssistantAgent, GroupChat, GroupChatManager

# Feedback-driven image generation using MAF
class FeedbackDrivenGenerationMAF:
    def __init__(self):
        # Generator creates images
        self.generator = AssistantAgent(
            name="ImageGenerator",
            llm_config={"model": "gpt-4", "api_key": "YOUR_API_KEY"},
            system_message="Generate images from text descriptions."
        )
        
        # Evaluator provides feedback
        self.evaluator = AssistantAgent(
            name="Evaluator",
            llm_config={"model": "gpt-4-vision", "api_key": "YOUR_API_KEY"},
            system_message="Evaluate images against descriptions. Identify issues and suggest improvements."
        )
        
        # Refiner coordinates improvements
        self.refiner = AssistantAgent(
            name="Refiner",
            llm_config={"model": "gpt-4", "api_key": "YOUR_API_KEY"},
            system_message="Coordinate refinement based on evaluator feedback."
        )
    
    def generate_with_feedback(self, description: str, max_iterations: int = 3):
        # Create iterative feedback loop
        groupchat = GroupChat(
            agents=[self.generator, self.evaluator, self.refiner],
            messages=[],
            max_round=max_iterations * 2,
        )
        
        manager = GroupChatManager(groupchat=groupchat, llm_config={"model": "gpt-4"})
        
        # Start generation with feedback loop - all agents' chat_messages track iterations
        self.generator.initiate_chat(
            manager,
            message=f"Generate image from: {description}\nThen iteratively refine based on feedback."
        )
        
        return {
            "generation_history": self.generator.chat_messages,
            "evaluation_history": self.evaluator.chat_messages,
            "final_result": self.refiner.chat_messages[-1]['content'] if self.refiner.chat_messages else None
        }
    
    def evaluate_fitness(self, description: str, image_quality_score: float):
        # Evaluate how well image matches description
        self.evaluator.receive_message({
            "role": "user",
            "content": f"Description: {description}\nQuality Score: {image_quality_score}\nAssess fitness."
        })
        return self.evaluator.chat_messages[-1]['content'] if self.evaluator.chat_messages else "Evaluated"

# Example
feedback_gen = FeedbackDrivenGenerationMAF()
result = feedback_gen.generate_with_feedback("A sunset over mountains with water reflection", max_iterations=3)
fitness = feedback_gen.evaluate_fitness("Mountain sunset", 0.85)
```

---

## 🔄 Human-in-the-Loop Refinement

Combine VLM feedback with human input:

```python
class HumanInTheLoopRefinement:
    def refine_image(self, image, description):
        """Get feedback from both VLM and human"""
        
        # 1. VLM analysis
        vlm_feedback = self.vlm_analyzer.analyze(image, description)
        
        # 2. Human review
        print(f"VLM found issues: {vlm_feedback['issues']}")
        human_feedback = input("Any additional feedback? > ")
        
        # 3. Combine
        combined_feedback = {
            **vlm_feedback,
            "human_feedback": human_feedback
        }
        
        # 4. Refine
        refined = self.refine_with_feedback(image, combined_feedback)
        
        return refined
    
    def refine_with_feedback(self, image, combined_feedback):
        """Apply both VLM and human feedback"""
        
        # VLM suggestions (automatic)
        for suggestion in combined_feedback['suggestions']:
            image = self.generator.inpaint(image, suggestion)
        
        # Human feedback (manual corrections)
        if combined_feedback['human_feedback']:
            image = self.generator.inpaint(image, combined_feedback['human_feedback'])
        
        return image
```

---

## 🎯 Adversarial Evaluation

Use VLM to find weaknesses in generated images:

```python
class AdversarialEvaluation:
    def find_weaknesses(self, image, description):
        """Adversarial: try to find flaws"""
        
        potential_issues = [
            "spatial relationships",
            "object count",
            "attribute binding",
            "realistic appearance",
            "lighting consistency",
            "perspective correctness"
        ]
        
        issues_found = []
        
        for aspect in potential_issues:
            question = f"Are the {aspect} in this image correct for the description: {description}?"
            answer = self.vlm.answer_question(image, question)
            
            if "no" in answer.lower():
                issues_found.append(aspect)
        
        return issues_found
```

---

## 🎯 Transfer Learning from Feedback

Learn general patterns from feedback across many images:

```python
class FeedbackLearner:
    def __init__(self):
        self.feedback_history = []
    
    def learn_patterns(self):
        """Extract reusable patterns from feedback"""
        
        # Analyze all past feedback
        common_issues = {}
        
        for feedback in self.feedback_history:
            for issue in feedback['issues']:
                common_issues[issue] = common_issues.get(issue, 0) + 1
        
        # Find most common issues
        most_common = sorted(common_issues.items(), key=lambda x: x[1], reverse=True)[:5]
        
        # Extract patterns
        patterns = {
            "spatial_relations_hard": most_common[0][0] in ["spatial relationships"],
            "object_count_error": most_common[1][0] in ["object count"],
            "detail_quality": most_common[2][0] in ["realistic appearance"]
        }
        
        return patterns
    
    def apply_patterns(self, image, description):
        """Use learned patterns in new generations"""
        
        patterns = self.learn_patterns()
        
        # Enhance prompts based on patterns
        enhanced_prompt = description
        
        if patterns["spatial_relations_hard"]:
            enhanced_prompt += "\nSpecific positions: clearly separate and position each object."
        
        if patterns["object_count_error"]:
            enhanced_prompt += "\nCount exactly: verify exact number of each type of object."
        
        if patterns["detail_quality"]:
            enhanced_prompt += "\nHigh detail: realistic textures and proportions."
        
        return enhanced_prompt
```

---

## 🎯 Key Takeaways

✅ **VLMs can evaluate** generated images against requirements

✅ **Iterative refinement** improves quality over multiple passes

✅ **Combine VLM and human feedback** for best results

✅ **Adversarial evaluation** finds weaknesses

✅ **Learn general patterns** from feedback history

✅ **Transfer learned patterns** to future generations
