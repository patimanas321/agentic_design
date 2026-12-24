# VLM Feedback and Human-in-the-Loop for Robust Image Generation

**Source**: VLM Feedback and Human-in-the-Loop for Robust Image Generation.pdf

## 🎯 Key Concepts

1. To make its process robust, the MuLan system needs an internal “critic” that can do the same.
2. VLM-feedback for self-correction
Ask
This is the third and final pillar of MuLan’s architecture: a VLM-feedback control loop.
3. The system
can attempt to correct the mistake before giving up and moving to the next stage.
4. This self-correction loop is a crucial design pattern.
5. By adding a critic agent to the system, the overall
process becomes significantly more reliable and robust.
6. Point to ponder: It’s useful to think of the MuLan system using different critics for different jobs.
7. In this system, the term “critic” refers specifically to text-image alignment, not aesthetic judgment.
8. Human-in-the-loop: Interactive and controllable generation
The self-correction loop we just discussed makes the agent more robust when operating autonomously.
9. However, the
MuLan system’s progressive, step-by-step nature unlocks another powerful capability: human-in-the-loop interaction.
10. Beyond the opaque process
Traditional, one-shot T2I models often feel like uninterpretable systems.
11. MuLan’s design fundamentally changes this dynamic.
12. How human interaction works
Ask
The agent is designed to pause between generation stages, displaying a preview and allowing the user to provide
feedback.

## 📌 Interview Prep Summary

1. Understand how
human-in-the-loop interaction allows real-time adjustments, making AI-powered generative processes more controllable and
reliable.
2. Provide feedback: If the VLM detects a mistake (e.
3. , the chair is red instead of green), it provides feedback to
adjust the hyperparameters of the diffusion model and triggers a re-generation of the current object.
4. It ensures that errors are caught and fixed immediately,
preventing them from derailing the entire generative process.
5. The critic’s job is
to ensure the generated scene matches the prompt’s factual constraints.
6. We provide a prompt, wait for the generation
to complete, and then see the final result.
7. How human interaction works
Ask
The agent is designed to pause between generation stages, displaying a preview and allowing the user to provide
feedback.
8. At any intermediate stage, a user can provide a simple, natural language instruction to guide the agent.
9. The top
and bottom branches show how a human user can provide natural language feedback at any intermediate step to make adjustments, such as
changing an object’s color, swapping an object entirely, or adding a new one.
10. ”
This level of interactive control is a direct benefit of an agentic, multi-step architecture.
11. The user selects a specific area (creating a “mask,”
which is analogous to MuLan’s “rough mask”) and provides a text prompt.
12. How it relates: Similar to Adobe’s tools, this feature allows for a step-by-step, interactive workflow.

## 💡 Examples & Applications

1. After each object is generated,
a Vision Language Model (VLM), such as LLaVA-1.
2. 5, is used as a critic.
3. Point to ponder: It’s useful to think of the MuLan system using different critics for different jobs.
4. In the last Ask
lesson, we saw it use a simple, fast critic (CLIP score) for the specific sub-problem of object overlap.
5. Here, it
2/7
VLM Feedback and Human-in-the-Loop for Robust Image Generation
uses a more powerful and comprehensive critic (the VLM) to judge the overall quality of each generated stage
against the original prompt.
6. Beyond the opaque process
Traditional, one-shot T2I models often feel like uninterpretable systems.
7. As it generates the scene one object at a time, it creates
natural checkpoints where a human user can monitor the progress and intervene to make adjustments mid-process.
8. This transforms the user from being a passive prompter into an active director of the creative process.
9. How human interaction works
Ask
The agent is designed to pause between generation stages, displaying a preview and allowing the user to provide
feedback.
10. At any intermediate stage, a user can provide a simple, natural language instruction to guide the agent.

## 🔗 Related Topics

- Architecture and design patterns
- System implementation strategies
- Performance optimization
- Scalability considerations
- Best practices and guidelines
