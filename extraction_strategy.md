# Browser-Based Course Content Extraction Strategy

## Status: ✅ Connected to Chrome via Computer Use

Chrome is successfully bound and the course sidebar shows ALL 12+ chapters with 20+ individual lessons.

## Extraction Approach

Since direct DOM manipulation isn't working with the Computer Use API, I will:

1. **Click on each lesson link** in the sidebar
2. **Wait for page load**
3. **Capture the entire page state** including text content
4. **Extract lesson title, content, and diagrams**
5. **Save to markdown files** in chronological order
6. **Move to next lesson** and repeat

## Lessons to Extract (in order)

### Module 1: Agent Design Fundamentals
- [ ] 1.1 Introduction to AI Agents
- [ ] 1.2 Agent Architecture: Core Agent Components
- [ ] 1.3 Agent Architecture: Components Interaction and Agent Memory
- [ ] 1.4 Structuring Agent Behavior: Agent Orchestration Patterns
- [ ] 1.5 Building Trustworthy Agents: Guardrails and Human Oversight
- [ ] 1.6 Key Challenges and Design Strategies

### Module 2: MACRS
- [ ] 2.1 Introduction to MACRS
- [ ] 2.2 Multi-Agent Act Planning Framework
- [ ] 2.3 User Feedback-Aware Reflection
- [ ] 2.4 Evaluating MACRS

### Module 3: Eureka
- [ ] 3.1 Eureka: Automating Reward Design
- [ ] 3.2 Zero-Shot Reward Generation
- [ ] 3.3 Evolutionary Search
- [ ] 3.4 Reward Reflection Mechanism
- [ ] 3.5 Human Feedback
- [ ] 3.6 Evaluating Eureka

### Module 4: Implementing Eureka
- [ ] 4.1 Agent Design and Code Structure
- [ ] 4.2 SetupAgent and Environment
- [ ] 4.3 Reward Generation Loop
- [ ] 4.4 Selection and Reflection
- [ ] 4.5 Loop Control and Exit Conditions

### Module 5: Applying Agentic Design Principles
- [x] 5.1 Thought Exercise: Smart Parking Agent (CURRENT)

### Module 6: ChainBuddy LLM Pipelines
- [ ] 6.1 Introduction to ChainBuddy
- [ ] 6.2 Requirement-Gathering Chat Assistant
- [ ] 6.3 Multi-Agent Pipeline Generation
- [ ] 6.4 Evaluating ChainBuddy

### Module 7: Web Agent Design
- [ ] 7.1 Multimodal Web Agent Challenge
- [ ] 7.2 WebVoyager's Architecture
- [ ] 7.3 Text vs. Multimodal Web Agents
- [ ] 7.4 Evaluating WebVoyager
- [ ] 7.5 Designing Self-Improving Web Agent

### Module 8: Implementing Web Agent
- [ ] 8.1 Running Multimodal Web Agent
- [ ] 8.2 Managing Browser State
- [ ] 8.3 Building Multimodal Tools
- [ ] 8.4 Assembling with Google ADK

### Module 9: MuLan (Multi-Object Diffusion)
- [ ] 9.1 MuLan Challenge
- [ ] 9.2 Planning and Progressive Generation
- [ ] 9.3 VLM-Feedback Control
- [ ] 9.4 Evaluating MuLan

### Module 10: AI Hospital
- [ ] 10.1 Multi-Agent Medical Diagnosis

### Module 11: OpenClaw
- [ ] 11.1 Designing Personal AI Assistant

### Module 12: Wrapping Up
- [ ] 12.1 Final Thoughts

## Implementation Plan

1. Create Node.js script using Computer Use API to automate navigation
2. For each lesson:
   - Extract lesson ID from sidebar link
   - Click the link to navigate
   - Wait for content to load
   - Capture full page state
   - Parse and extract text content
   - Save to markdown file
3. Compile all lessons into final documentation

## Next Step
Extract full content from Module 5.1 (currently displayed) and start building the extraction automation.

