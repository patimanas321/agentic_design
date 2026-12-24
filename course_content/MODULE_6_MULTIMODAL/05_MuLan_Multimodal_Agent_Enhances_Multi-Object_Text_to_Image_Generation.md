# MuLan Multimodal Agent Enhances Multi-Object Text to Image Generation

**Source**: MuLan Multimodal Agent Enhances Multi-Object Text to Image Generation.pdf

## 🎯 Key Concepts

1. Learn how its architecture uses LLM planning, progressive diffusion, and VLM feedback for enhanced control, self-
correction, and accuracy in creating detailed images.
2. an agentic architecture
In recent years, we’ve seen an explosion in the capabilities of text-to-image (T2I) models.
3. These AI systems can take
a simple text prompt and produce visually appealing, high-quality images in a single step.
4. However, as agentic system designers, our goal is to think beyond the capabilities of a single model call and consideArsk
the architecture of the entire system.
5. The inherent architectural limitation of a “one-shot” generative process is its
1/5
MuLan Multimodal Agent Enhances Multi-Object Text to Image Generation
lack of fine-grained control, interactivity, and a mechanism for self-correction.
6. This is where an agentic system
design offers a different architectural approach.
7. MuLan: A “divide and conquer” approach to image generation
To solve the challenges of control and reliability in complex image generation, we can transform the process from a
single action into a multi-step project managed by an agent.
8. This is the core idea behind MuLan, a training-free
system that uses a multimodal-LLM to generate complex images by mimicking the workflow of a human painter.
9. MuLan is designed to do the same.
10. Instead of trying to solve the entire complex prompt in a single step, MuLan uses a “divide and conquer” strategy.
11. 5
control
MiniGPT-4
Attention
BLIP
guidance
OpenFlamingo
Fuyu-8B
object n
Image from
stage n-1
stage 1 to N
Final result
Architecture of a multimodal-LLM agent for progressive and interactive multi-object diffusion
1.
12. 4/5
MuLan Multimodal Agent Enhances Multi-Object Text to Image Generation
2.

## 📌 Interview Prep Summary

1. As the underlying models
have improved, their ability to handle compositional requests has improved remarkably.
2. MuLan: A “divide and conquer” approach to image generation
To solve the challenges of control and reliability in complex image generation, we can transform the process from a
single action into a multi-step project managed by an agent.
3. Instead of trying to solve the entire complex prompt in a single step, MuLan uses a “divide and conquer” strategy.
4. This
sequential, step-by-step process is the key to its improved reliability and control.
5. To ensure the object is placed correctly within
its planned mask, the system uses a technique called backward cross-attention guidance.
6. If it detects a mistake, it provides feedback to the diffusion
model to re-generate the object before moving to the next stage.
7. This layered design, combining planning, sequential action, and a feedback loop, allows MuLan to handle complex
compositional prompts with much greater accuracy and control than a traditional, one-shot T2I model.

## 💡 Examples & Applications

1. Learn how its architecture uses LLM planning, progressive diffusion, and VLM feedback for enhanced control, self-
correction, and accuracy in creating detailed images.
2. , a yellow chair instead of a green
one) and incorrect spatial positions in the outputs from standard models like SD-v1.
3. This is the core idea behind MuLan, a training-free
system that uses a multimodal-LLM to generate complex images by mimicking the workflow of a human painter.
4. Instead of trying to solve the entire complex prompt in a single step, MuLan uses a “divide and conquer” strategy.
5. It decomposes the user’s original, complex
prompt into an ordered sequence of simpler sub-prompts, each focused on generating just a single object.
6. Progressive, single-object diffusion: A standard, pre-trained diffusion model is then used as a tool to generate
the objects one at a time.
7. To ensure the object is placed correctly within
its planned mask, the system uses a technique called backward cross-attention guidance.

## 🔗 Related Topics

- Architecture and design patterns
- System implementation strategies
- Performance optimization
- Scalability considerations
- Best practices and guidelines
