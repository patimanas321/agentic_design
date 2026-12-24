# Evaluating MuLan for Multimodal AI Image Generation

**Source**: Evaluating MuLan for Multimodal AI Image Generation.pdf

## 🎯 Key Concepts

1. Understand the evaluation framework, performance benefits of feedback
control, and practical design principles for building reliable multimodal AI agents.
2. We’ve explored MuLan’s innovative, multi-step architecture.
3. But how do we prove that this agentic system design is
actually more effective than a standard, one-shot approach? To answer this, the researchers needed a rigorous way
to evaluate its performance on complex, multi-object prompts.
4. This separation prevents a potential conflict of interest where the
system could be judged by the same model that helped create the image.
5. Performance results
With the evaluation framework in place, we can now analyze the results to see how MuLan’s agentic system design
compares to other methods.
6. The findings clearly demonstrate the value of the “divide and conquer” strategy.
7. ” This demonstrates the effectiveness of its agentic,
step-by-step approach
Method Object completeness Attribute bindings Spatial relationships Overall
Structure Diffusion 88.
8. This demonstrates that by breaking the complex task into a sequence of simpler, single-object generation steps, the
system can handle detailed constraints with much higher accuracy.
9. This consistency
confirms MuLan’s superior performance and also reinforces a key takeaway from our previous chapter which is that a
powerful VLM can be a reliable and scalable tool for evaluating complex, multimodal agent outputs.
10. The quantitative results show that MuLan’s architecture is effective, but to truly understand why it’s effective, we need
to perform an ablation study.
11. This is a common and powerful technique in system design where we systematically
remove a key component of the system and measure the drop in performance.
12. Proving the value of the VLM-feedback control
Ask
The most critical ablation study performed on MuLan was to remove the VLM-feedback control module.

## 📌 Interview Prep Summary

1. Understand the evaluation framework, performance benefits of feedback
control, and practical design principles for building reliable multimodal AI agents.
2. This questionnaire broke down the evaluation into three key, measurable aspects.
3. It’s important to note that the VLM used as the “critic” during the generation process (LLaVA-1.
4. 3/7
Evaluating MuLan for Multimodal AI Image Generation
To ensure a fair comparison, all methods used the same base diffusion model and comparable sampling steps.
5. MuLan’s multi-stage loop inherently requires a higher wall-clock time to generate an image, but this trade-off
results in significantly improved alignment with the prompt.
6. This consistency
confirms MuLan’s superior performance and also reinforces a key takeaway from our previous chapter which is that a
powerful VLM can be a reliable and scalable tool for evaluating complex, multimodal agent outputs.
7. This is a common and powerful technique in system design where we systematically
remove a key component of the system and measure the drop in performance.
8. As designers, it’s just as important to
understand what a system can’t do.
9. The key limitations are mentioned below.
10. Key takeaways for agentic system designers
The entire MuLan case study, from its architecture to its evaluation, provides us with a set of powerful, reusable
design principles that we can apply to a wide range of complex generative tasks.
11. This approach allows us to use less capable models to achieve a result that would otherwise require a
much larger, monolithic one.

## 💡 Examples & Applications

1. Ask
Expansion: To broaden the scope, they used ChatGPT to generate hundreds of new prompts with diverse
objects, relationships, and attributes.
2. 1/7
Evaluating MuLan for Multimodal AI Image Generation
Curation: Finally, they manually selected the most difficult prompts that state-of-the-art models like SDXL
consistently failed to generate correctly.
3. The evaluation benchmark for MuLan was curated by collecting prompts from multiple sources, including existing benchmarks and LLM-
generated examples.
4. Ask
Evaluation metrics via questionnaire
2/7
Evaluating MuLan for Multimodal AI Image Generation
Evaluating the “correctness” of a generated image can be subjective.
5. It’s important to note that the VLM used as the “critic” during the generation process (LLaVA-1.
6. 5) was different from
the VLM used as the final evaluator (GPT-4V).
7. 3/7
Evaluating MuLan for Multimodal AI Image Generation
To ensure a fair comparison, all methods used the same base diffusion model and comparable sampling steps.
8. Attribute bindings: MuLan is far more accurate at assigning the correct attributes (like color) to the correct
objects.
9. This consistency
confirms MuLan’s superior performance and also reinforces a key takeaway from our previous chapter which is that a
powerful VLM can be a reliable and scalable tool for evaluating complex, multimodal agent outputs.
10. In this
version of the system, the agent still used the LLM planner to decompose the prompt and the diffusion model to
5/7
Evaluating MuLan for Multimodal AI Image Generation
generate objects progressively.

## 🔗 Related Topics

- Architecture and design patterns
- System implementation strategies
- Performance optimization
- Scalability considerations
- Best practices and guidelines
