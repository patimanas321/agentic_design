# MuLan's Planning Strategy for Progressive Multi-Object Generation

**Source**: MuLan's Planning Strategy for Progressive Multi-Object Generation.pdf

## 🎯 Key Concepts

1. In our last lesson, we introduced MuLan’s “divide and conquer” strategy.
2. In this lesson, we’ll
explore the first pillar of this architecture in detail: how the agent creates its initial plan.
3. 1/8
MuLan's Planning Strategy for Progressive Multi-Object Generation
Creating an ordered sequence of sub-prompts
The first pillar of MuLan’s architecture is the “global plan,” created by an LLM before any image generation begins.
4. 2/8
MuLan's Planning Strategy for Progressive Multi-Object Generation
Global planning prompt: You are an excellent painter.
5. 3/8
MuLan's Planning Strategy for Progressive Multi-Object Generation
Stage 2 sub-prompt: "A wide blue cylinder to the right of the green pyramid".
6. Creating this complete, step-by-
step plan before any generation begins is a perfect example of the plan-and-execute pattern in action.
7. With this
sequence of simple, ordered tasks, the agent is now ready to pick up its “brush,” the diffusion model.
8. A training-free system: It’s crucial to understand that MuLan is a training-free agent.
9. Its intelligence comes from the
system’s architecture, not from custom model training.
10. This is a key advantage, making the system more flexible
and easier to adapt.
11. Conditional single-object diffusion
With the global plan and the sequence of sub-prompts ready, the agent moves to the second stage: progressive
generation.
12. This is where the agentic system design becomes more dynamic.

## 📌 Interview Prep Summary

1. Discover attention guidance and candidate selection techniques to handle overlaps, allowing MuLan to generate detailed
multi-object images step-by-step.
2. The key here is that each new
sub-prompt is conditioned on previously generated objects, which directly includes the necessary spatial
relationship.
3. This global plan provides a foundational roadmap for the entire generation process.
4. This is a key advantage, making the system more flexible
and easier to adapt.
5. While the global plan from the first module
provided the what and the order, the exact where and how big for each object is determined in real-time at each Ask
step.
6. , “A wide blue cylinder to the right of the green pyramid”), the LLM
determines two key things.
7. Mini Map AI Features
Single-object generation with attention guidance
With this rough mask in place, the system now needs to ensure that the diffusion model actually generates the new
object inside that designated area.
8. Handling object overlapping
A key challenge in multi-object scenes is handling overlaps, which is explicitly addressed by MuLan’s design.

## 💡 Examples & Applications

1. At the very beginning of the process, before any image generation
happens, an LLM is used to create a global plan.
2. It takes the user’s single, complex prompt and decomposes it into
an ordered sequence of objects to be generated.
3. The goal is to decompose the user’s single, complex prompt into an ordered sequence of simpler sub-prompts.
4. The
Ask
prompt template used is as follows.
5. Let’s see how it applies given the following image description as an example.
6. This order is then used
to generate the final, actionable plan, which is a sequence of conditional sub-prompts.
7. The key here is that each new
sub-prompt is conditioned on previously generated objects, which directly includes the necessary spatial
relationship.
8. Creating this complete, step-by-
step plan before any generation begins is a perfect example of the plan-and-execute pattern in action.
9. It doesn’t use a specially
fine-tuned model.
10. Instead, it cleverly orchestrates a team of pre-existing, general-purpose models (a powerful
LLM like GPT-4, a VLM like LLaVA, and a standard stable diffusion model).

## 🔗 Related Topics

- Architecture and design patterns
- System implementation strategies
- Performance optimization
- Scalability considerations
- Best practices and guidelines
