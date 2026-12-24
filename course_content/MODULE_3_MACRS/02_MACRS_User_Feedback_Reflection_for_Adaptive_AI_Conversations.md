# MACRS User Feedback Reflection for Adaptive AI Conversations

**Source**: MACRS User Feedback Reflection for Adaptive AI Conversations.pdf

## 🎯 Key Concepts

1. Whatever the reason, a fixed system wouldn’t notice.
2. That’s why a well-designed agentic system can’t just plan its moves.
3. This reflection
functionality is handled by distinct LLM-based components, acting as specialized critics or evaluator agents.
4. Their
sole job is to analyze the conversation’s performance and generate structured feedback to improve the primary
agents (responder and planner agents).
5. User
Dialogue
flow planning Sure! Are you
looking for classic
System output
films or more
recent ones?
MACRS
Planner agent
I would like to
find some
recent ones.
6. User
After generating a response through multiple agents and the planner, MACRS observes how the user reacts.
7. But how exactly does it do that?
MACRS incorporates reflection at two levels, each guided by different types of feedback:
Information-level reflection helps the system refine its understanding of what the user wants.
8. Strategy-level reflection helps the system adjust how it chooses to act next.
9. It focuses on immediate, in-session adaptation rather than triggering broader, Ask
long-term updates to the underlying models or system-wide strategic re-weighting.
10. MACRS’s information-level reflection is designed to pick up on this behavioral feedback, and use it to sharpen the
system’s understanding of the user.
11. Response patterns: Whether the user answered a question, ignored it, or changed the topic.
12. This profile is shared with the three responder agents (asking, recommending,
Ask
and chit-chatting), so each one can tailor its output more intelligently.

## 📌 Interview Prep Summary

1. 1/11
MACRS User Feedback Reflection for Adaptive AI Conversations
This is the real-world challenge of goal-directed dialogue: things change mid-conversation.
2. Their
sole job is to analyze the conversation’s performance and generate structured feedback to improve the primary
agents (responder and planner agents).
3. What kind of feedback does it learn from?
Some of the key signals it tracks include:
Browsing behavior: Which items the user clicked on, skipped, or spent more time viewing.
4. This adjustment is primarily achieved by dynamically modifying the context, and instructions provided to the agents’
LLMs for subsequent turns.
5. The updated user profiles, strategy suggestions, and corrective experiences are fed into
the agents’ prompts, allowing them to adapt their behavior and decision-making in real-time.
6. Ask
Aspect Information-Level Reflection Strategy-Level Reflection
Purpose Understand what the user wants Improve how the system behaves
9/11
MACRS User Feedback Reflection for Adaptive AI Conversations
Input User feedback, behavior patterns (e.
7. The other loop improves the method of conversation by learning from past missteps.
8. This dual-reflection structure ensures that we are not just being reactive, but strategically self-improving, even during
a single user session.

## 💡 Examples & Applications

1. Understand how MACRS analyzes user behavior and failed interactions to update user profiles and dialogue strategies
dynamically during conversations, enhancing responsiveness and personalization.
2. Imagine this: a user is chatting with a recommendation assistant.
3. The assistant asks all the right questions, suggests
a movie that matches the preferences, and the user skips it without responding.
4. What happened?
The assistant might have missed subtle cues in the user’s behavior.
5. Maybe the movie
sounded right on paper, but didn’t match the user’s mood.
6. Maybe the user had just seen that title elsewhere and
didn’t want it again.
7. It would try again with a similar suggestion, or keep asking Ask
more questions, unaware that it’s starting to frustrate the user.
8. 1/11
MACRS User Feedback Reflection for Adaptive AI Conversations
This is the real-world challenge of goal-directed dialogue: things change mid-conversation.
9. Users
respond indirectly.
10. This is exactly what MACRS does through its user feedback-aware reflection mechanism.

## 🔗 Related Topics

- Architecture and design patterns
- System implementation strategies
- Performance optimization
- Scalability considerations
- Best practices and guidelines
