# MACRS: Evaluation and Performance Analysis

## Evaluation Philosophy
Agentic systems must be assessed holistically:
- **Not just**: Individual output accuracy
- **But**: Strategic reasoning, adaptation, goal progress over time
- **In dynamic**: Unpredictable, conversational environments

## Experimental Setup

### Simulation Framework
- **Tool**: LLM-based user simulator (GPT-3.5)
- **Conditioned on**: Item catalog + target user preferences
- **Behavior**: Responds naturally, selects/ignores recommendations, evolves preferences
- **Benefit**: Consistency and reproducibility across test cases

### Important Caveat
When simulator and system use same LLM family, results can show positive bias
→ Subsequent human evaluation needed for real-world confirmation

### What Was Tested
✅ Preference collection through dialogue
✅ Behavioral adaptation across turns
✅ Recommendation relevance and persuasiveness
✅ Recovery from failures or uncooperative users

**What Wasn't Explicitly Tested**:
- Extreme user impatience
- Highly ambiguous preferences outside simulator scope
- Specific error recovery (tool failures, API errors)

## Key Evaluation Metrics

### 1. Success Rate
- **Definition**: User selected a recommended item before dialogue ended
- **What it measures**: Goal completion
- **Agentic interpretation**: Did the system achieve its objective?

### 2. Hit Ratio@K
- **Definition**: Correct item appeared in top-K recommendations
- **What it measures**: Ranking quality and personalization
- **Agentic interpretation**: Can the system surface relevant options efficiently?

### 3. Average Number of Turns
- **Definition**: How many dialogue turns to reach success
- **What it measures**: Efficiency
- **Agentic interpretation**: Does system elicit enough info without dithering or repeating?

**Together**: Reveals goal achievement + quality + efficiency

## MACRS vs. Baselines

### Comparative Results

| Model | Success Rate | Hit Ratio@K | Avg. Turns |
|-------|--------------|-------------|-----------|
| Fine-tuned GPT | 40.2% | 58.6% | 7.9 |
| GPT-RS (rule-based) | 42.5% | 60.1% | 7.4 |
| GPT-RL (reinforcement learning) | 48.7% | 64.3% | 6.8 |
| **MACRS** | **58.3%** | **69.5%** | **5.9** |

### Performance Gains Explained

**Higher Success Rate (58.3% vs. 48.7%)**
- Modular design enabled better strategy control
- System guided users more purposefully toward recommendations
- Clear role separation prevented conflicting behaviors

**Higher Hit Ratio@K (69.5% vs. 64.3%)**
- User modeling + reflection mechanisms improved personalization
- Responder agents recommended items more aligned with inferred preferences
- Implicit signal detection caught subtle preference patterns

**Fewer Dialogue Turns (5.9 vs. 6.8)**
- Better timing and strategic transitions
- Adaptive planning prevented repetitive questioning
- System moved toward goals more efficiently

## Design Features → Performance Impact

| Design Feature | What It Enables | Performance Gain |
|---|---|---|
| **Multi-agent role specialization** | Delegates asking, recommending, chit-chatting to focused agents | Higher dialogue diversity, improved goal alignment |
| **Central planner with reasoning** | Selects optimal response based on context and user state | Fewer redundant turns, higher success rate |
| **Shared user profile memory** | Maintains persistent, structured preference data across turns | Better personalization, more relevant recommendations |
| **Feedback-aware reflection** | Learns from behavior and adjusts dialogue strategy | Increased adaptability, reduced recommendation failures |

## Ablation Studies: Testing Component Importance

**Methodology**: Disable one component at a time, measure performance degradation

### Ablation Results

| Ablation | Impact |
|----------|--------|
| Without information-level reflection | No user preference updates from implicit signals → ↓ personalization |
| Without strategy-level reflection | Planner/responders don't learn from failures → ↓ adaptability |
| Without multi-agent separation | Single agent generates all responses → ↓ strategic control, ↓ success rate |
| Without planner | Candidate responses chosen randomly → ↓ goal progress, ↓ efficiency |

**Key finding**: Each component essential for performance; removing any caused significant degradation, especially in success rate and recommendation timing.

## Critical Insights

### Why Gains Came from Architecture, Not Just Scaling
✅ MACRS didn't use a larger LLM than baselines
✅ Gains came from **smarter system design**
✅ Coordination, planning, and reflection architecture drove results
❌ Scaling the LLM alone wouldn't achieve same benefits

### Generalizability Limitations
- LLM-based simulators may favor LLM-based systems
- Real human users might behave differently
- Edge cases (impatience, ambiguity) untested
- **Recommendation**: Follow with human evaluation studies

## Takeaway for Agentic System Designers

1. **Optimize the system, not just the model**
2. **Measure goal progress** over time, not one-shot accuracy
3. **Test coordination** through ablation studies
4. **Validate with realistic simulation** before human evaluation
5. **Plan for real-world validation** (simulators show potential, not proof)
