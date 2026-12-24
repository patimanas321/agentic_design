# Module 11: OpenClaw Personal Assistant

## Learning Objectives
- Design personal assistant agents with long-term memory
- Implement user preference learning and personalization
- Build multi-step task planning and execution systems
- Design natural conversations with context awareness
- Manage agent state and user relationships
- Integrate multiple tools and services seamlessly
- Handle interruptions, clarifications, and corrections

## Table of Contents
1. [Personal Assistant Fundamentals](#personal-assistant-fundamentals)
2. [Memory and Context Management](#memory-and-context-management)
3. [User Preference Learning](#user-preference-learning)
4. [Task Planning and Execution](#task-planning-and-execution)
5. [Natural Conversation Handling](#natural-conversation-handling)
6. [Integration Architecture](#integration-architecture)
7. [Learning from Interactions](#learning-from-interactions)
8. [Key Takeaways](#key-takeaways)

## Personal Assistant Fundamentals

### What is a Personal Assistant Agent?
A personal assistant combines:
- **Persistent Memory**: Remembers past interactions, preferences, context
- **Personalization**: Adapts to individual user style and needs
- **Proactive Help**: Anticipates user needs
- **Multi-domain**: Handles calendar, email, search, shopping, etc.
- **Natural Interaction**: Understands intent from conversational language
- **Learning**: Improves through every interaction

### Capability Matrix
```
           Task Execution
              ▲
              │  ┌─────────────────┐
        High  │  │  OpenClaw       │ (Full-service assistant)
              │  │  - Calendar     │
              │  │  - Email        │
              │  │  - Tasks        │
              │  │  - Shopping     │
              │  └────────┬────────┘
              │          /│\
              │         / │ \
         Med  │        /  │  \
              │   ┌────┐ ┌───┐ ┌──────┐
              │   │Info│ │Bot│ │Helper│
              │   └────┘ └───┘ └──────┘
              │
         Low  │  ┌─────────────────┐
              │  │ Simple Search   │
              │  └─────────────────┘
              └──────────────────────────▶
                  Personalization Level
```

## Memory and Context Management

### Multi-Level Memory Architecture

```python
class PersonalAssistantMemory:
    """Hierarchical memory system"""
    
    def __init__(self, user_id: str):
        self.user_id = user_id
        
        # Level 1: Working Memory (current conversation)
        self.working_memory = {
            'current_conversation': [],
            'recent_context': {},
            'active_tasks': []
        }
        
        # Level 2: Short-term Memory (session, ~24 hours)
        self.short_term_memory = {
            'recent_interactions': [],
            'pending_items': [],
            'temporary_preferences': {}
        }
        
        # Level 3: Long-term Memory (persistent)
        self.long_term_memory = {
            'user_profile': {},
            'preferences': {},
            'relationships': {},
            'historical_patterns': {}
        }
        
    async def add_interaction(self, interaction: Dict):
        """Add conversation turn to memory"""
        
        # Immediate: working memory
        self.working_memory['current_conversation'].append(interaction)
        
        # Extract key facts
        facts = await self._extract_facts(interaction)
        
        # Update appropriate memory level
        for fact in facts:
            if fact['type'] == 'immediate':
                self.working_memory['recent_context'][fact['key']] = fact['value']
            elif fact['type'] == 'temporal':
                self.short_term_memory['temporary_preferences'][fact['key']] = {
                    'value': fact['value'],
                    'expires': datetime.now() + timedelta(hours=24)
                }
            elif fact['type'] == 'permanent':
                self.long_term_memory['preferences'][fact['key']] = fact['value']
                
    async def get_context(self, context_type: str = 'full') -> Dict:
        """Retrieve relevant context for decision-making"""
        
        if context_type == 'full':
            return {
                'working': self.working_memory,
                'short_term': self.short_term_memory,
                'long_term': self.long_term_memory
            }
        elif context_type == 'immediate':
            return self.working_memory['recent_context']
        elif context_type == 'user_profile':
            return self.long_term_memory['user_profile']
            
    async def _extract_facts(self, interaction: Dict) -> List[Dict]:
        """Extract memorable facts from interaction"""
        
        # Use LLM to identify key facts
        prompt = f"""
        From this interaction, extract key facts to remember about the user.
        
        Interaction:
        {interaction['text']}
        
        Categorize each fact as:
        - immediate: matters for this conversation
        - temporal: matters for today/tomorrow (~24h)
        - permanent: user preference or relationship
        
        Return JSON array of {{type, key, value}}
        """
        
        response = await self.llm.generate(prompt)
        return json.loads(response)
```

### Context Window Management

```python
class ContextWindowManager:
    """Manage what gets included in LLM context"""
    
    def __init__(self, max_tokens: int = 4000):
        self.max_tokens = max_tokens
        self.token_budget = {
            'recent_conversation': 1500,  # ~6-8 turns
            'user_facts': 500,             # Key preferences
            'active_tasks': 300,           # Current objectives
            'working_context': 300,        # Immediate context
            'system_prompt': 400           # Instructions
        }
        
    async def build_context(self, memory: PersonalAssistantMemory) -> Dict:
        """
        Build optimized context for LLM
        Only include most relevant information
        """
        
        context = {}
        
        # 1. System prompt
        context['system'] = self._get_system_prompt()
        
        # 2. Recent conversation (most recent first)
        conversation = memory.working_memory['current_conversation']
        context['conversation'] = self._summarize_conversation(
            conversation,
            max_tokens=self.token_budget['recent_conversation']
        )
        
        # 3. User facts
        context['user_facts'] = self._extract_key_facts(memory)
        
        # 4. Active tasks
        context['active_tasks'] = memory.working_memory['active_tasks'][:3]
        
        # 5. Immediate context
        context['working_context'] = memory.working_memory['recent_context']
        
        return context
        
    def _summarize_conversation(self, conversation: List[Dict], max_tokens: int) -> str:
        """Compress conversation while preserving key info"""
        
        # Keep full recent turns, summarize older ones
        full_turns = conversation[-4:]  # Last 4 turns
        older_turns = conversation[:-4]
        
        # Summarize older turns
        summary = ""
        if older_turns:
            summary = f"[Earlier: {len(older_turns)} turns about " + \
                     f"{', '.join(set(t.get('topic') for t in older_turns if 'topic' in t))}]\n"
                     
        # Add full recent turns
        for turn in full_turns:
            role = "User" if turn['role'] == 'user' else "Assistant"
            summary += f"{role}: {turn['text'][:200]}\n"
            
        return summary
```

## User Preference Learning

### Implicit Preference Extraction

```python
class PreferenceExtractor:
    """Learn user preferences from interactions"""
    
    async def extract_preference(self, interaction: Dict) -> Dict:
        """
        Extract preference from user interaction
        
        Examples:
        "I prefer emails in the morning" → time preference
        "Usually book through Uber" → service preference
        "Don't call me after 9pm" → boundary preference
        """
        
        prompt = f"""
        From this user statement, extract preference information.
        
        Statement: {interaction['text']}
        
        Return JSON:
        {{
          "preference_type": "category",
          "attribute": "specific attribute",
          "value": "value or choice",
          "confidence": 0.0-1.0,
          "scope": "global|time-based|context-based",
          "learned_at": "timestamp"
        }}
        """
        
        response = await self.llm.generate(prompt)
        preference = json.loads(response)
        
        # Validate confidence
        if preference['confidence'] > 0.7:
            await self.store_preference(preference)
            
        return preference
        
    async def store_preference(self, preference: Dict):
        """Store learned preference"""
        
        pref_key = f"{preference['preference_type']}_{preference['attribute']}"
        
        # Update or create
        if pref_key in self.preference_store:
            # Merge with existing
            existing = self.preference_store[pref_key]
            merged = self._merge_preferences(existing, preference)
            self.preference_store[pref_key] = merged
        else:
            self.preference_store[pref_key] = preference
```

### Preference-Driven Defaults

```python
class PreferenceApplier:
    """Apply learned preferences to decisions"""
    
    async def apply_preferences(self, task: Dict, user_prefs: Dict) -> Dict:
        """
        Modify task execution based on preferences
        """
        
        # Email example
        if task['type'] == 'send_email':
            # Apply timing preference
            if 'send_time_preference' in user_prefs:
                task['send_at'] = user_prefs['send_time_preference']
                
            # Apply format preference
            if 'email_format_preference' in user_prefs:
                task['format'] = user_prefs['email_format_preference']
                
        # Calendar example
        elif task['type'] == 'schedule_meeting':
            # Apply working hours preference
            if 'working_hours' in user_prefs:
                task['avoid_times'] = self._get_non_working_hours(
                    user_prefs['working_hours']
                )
                
            # Apply meeting duration preference
            if 'meeting_duration_preference' in user_prefs:
                task['duration'] = user_prefs['meeting_duration_preference']
                
        return task
        
    def _get_non_working_hours(self, working_hours: Dict) -> List[tuple]:
        """Calculate non-working hours for calendar blocking"""
        
        # working_hours: {'start': '9am', 'end': '5pm', 'days': ['Mon-Fri']}
        hours = []
        
        # Non-working hours: before start and after end
        hours.append((0, convert_time(working_hours['start'])))
        hours.append((convert_time(working_hours['end']), 24))
        
        return hours
```

## Task Planning and Execution

### Multi-Step Task Decomposition

```python
class TaskPlanner:
    """Decompose user requests into executable steps"""
    
    async def plan_task(self, user_request: str) -> Dict:
        """
        Convert natural language request to task plan
        """
        
        # Understand user intent
        intent = await self.intent_classifier.classify(user_request)
        
        # Decompose into subtasks
        subtasks = await self.decompose(user_request, intent)
        
        # Order and prioritize
        ordered_tasks = self.order_tasks(subtasks)
        
        # Add error handling and contingencies
        robust_plan = self.add_error_handling(ordered_tasks)
        
        return {
            'intent': intent,
            'subtasks': robust_plan,
            'estimated_time': sum(t.get('estimated_time', 0) for t in robust_plan),
            'requires_confirmation': self._needs_confirmation(robust_plan)
        }
        
    async def decompose(self, request: str, intent: str) -> List[Dict]:
        """
        Break down complex request into steps
        
        Example:
        "Schedule a meeting with John next Tuesday and send him a prep doc"
        
        Becomes:
        1. Find John's availability next Tuesday
        2. Check my calendar for conflicts
        3. Create calendar invite
        4. Create/find prep document
        5. Share with John
        6. Send email confirming meeting
        """
        
        prompt = f"""
        Request: {request}
        Intent: {intent}
        
        Break this into ordered steps I can execute.
        For each step:
        1. Description
        2. Required inputs
        3. Expected output
        4. Error handling
        5. Estimated time
        
        Return as JSON array.
        """
        
        response = await self.llm.generate(prompt)
        return json.loads(response)
```

### Execution with Monitoring

```python
class TaskExecutor:
    """Execute planned tasks with monitoring"""
    
    async def execute_plan(self, plan: Dict) -> Dict:
        """
        Execute task plan with error recovery
        """
        
        results = {
            'completed': [],
            'pending': [],
            'failed': [],
            'next_step': None
        }
        
        for idx, task in enumerate(plan['subtasks']):
            try:
                # Execute task
                result = await self._execute_single_task(task)
                results['completed'].append(result)
                
            except UserConfirmationNeeded as e:
                # Need user input before continuing
                results['pending'].append({
                    'task_index': idx,
                    'task': task,
                    'confirmation_needed': e.message,
                    'options': e.options
                })
                results['next_step'] = f"Awaiting user confirmation for: {e.message}"
                break
                
            except RecoverableError as e:
                # Try alternate approach
                result = await self._try_alternate_approach(task, e)
                results['completed'].append(result)
                
            except FatalError as e:
                # Can't proceed
                results['failed'].append({
                    'task': task,
                    'error': str(e)
                })
                break
                
        return results
        
    async def _execute_single_task(self, task: Dict):
        """Execute individual task"""
        
        task_type = task['type']
        
        if task_type == 'email':
            return await self.email_service.send(task)
        elif task_type == 'calendar':
            return await self.calendar_service.create_event(task)
        elif task_type == 'search':
            return await self.search_service.search(task)
        elif task_type == 'document':
            return await self.document_service.create(task)
        # ... other task types
```

## Natural Conversation Handling

### Intent and Entity Recognition

```python
class ConversationUnderstanding:
    """Parse user utterances into structured actions"""
    
    async def understand(self, user_input: str, context: Dict) -> Dict:
        """
        Parse: "Can you email John that the meeting is rescheduled to Friday?"
        
        Returns:
        {
          'intent': 'send_email',
          'entities': {
            'recipient': 'John',
            'subject_implied': 'Meeting rescheduled',
            'content': 'The meeting is rescheduled to Friday',
            'task_reference': 'John meeting'
          },
          'confidence': 0.95
        }
        """
        
        # Named Entity Recognition
        entities = await self.ner.extract(user_input)
        
        # Intent classification
        intent = await self.intent_classifier.classify(user_input)
        
        # Entity linking to context
        linked_entities = self._link_to_context(entities, context)
        
        # Resolve ambiguities
        resolved = await self._resolve_ambiguities(linked_entities, context)
        
        return {
            'intent': intent,
            'entities': resolved,
            'confidence': self._calculate_confidence(intent, resolved),
            'requires_clarification': self._needs_clarification(resolved)
        }
        
    def _link_to_context(self, entities: Dict, context: Dict) -> Dict:
        """
        Link entities to known information
        
        "John" → user has a contact named "John Anderson" with email john@acme.com
        """
        
        linked = entities.copy()
        
        for entity_type, entity_value in entities.items():
            if entity_type == 'person':
                # Find person in contacts
                contact = self._find_contact(entity_value, context)
                if contact:
                    linked[f'{entity_type}_resolved'] = contact
                    
            elif entity_type == 'date':
                # Resolve relative dates
                resolved_date = self._resolve_relative_date(entity_value)
                linked[f'{entity_type}_resolved'] = resolved_date
                
        return linked
```

### Clarification and Confirmation

```python
class ClarificationHandler:
    """Handle ambiguous requests"""
    
    async def clarify(self, understanding: Dict) -> Dict:
        """
        When ambiguous, ask user clarifying questions
        """
        
        issues = understanding.get('ambiguities', [])
        
        if not issues:
            return understanding
            
        # Ask for clarification
        questions = []
        for issue in issues:
            if issue['type'] == 'ambiguous_recipient':
                # Multiple people named "John"
                contacts = issue['candidates']
                questions.append({
                    'question': f"Which John? {', '.join(c['name'] for c in contacts)}",
                    'options': [c['email'] for c in contacts]
                })
                
            elif issue['type'] == 'relative_date':
                # "Next week" is ambiguous
                questions.append({
                    'question': f"When exactly? (Suggested: {issue['suggestion']})",
                    'options': issue['options']
                })
                
        return {
            'understanding': understanding,
            'clarification_needed': True,
            'questions': questions,
            'can_infer_from_context': self._can_infer(understanding)
        }
        
    async def handle_correction(self, original: Dict, correction: str) -> Dict:
        """
        User says "No, I meant the other John"
        Update understanding and proceed
        """
        
        # Apply correction
        corrected = self._apply_correction(original, correction)
        
        # Learn from correction (update preferences if pattern)
        await self._learn_from_correction(original, correction)
        
        return corrected
```

## Integration Architecture

### Multi-Service Integration

```
┌─────────────────────────────────────────────────────────┐
│          OpenClaw Personal Assistant                    │
├─────────────────────────────────────────────────────────┤
│                                                          │
│  ┌────────────────────────────────────────────────────┐ │
│  │  Natural Language Understanding                   │ │
│  │  - Intent classification                          │ │
│  │  - Entity extraction                              │ │
│  │  - Context linking                                │ │
│  └──────────────────┬─────────────────────────────────┘ │
│                     │                                    │
│                     ▼                                    │
│  ┌────────────────────────────────────────────────────┐ │
│  │  Task Planning & Orchestration                    │ │
│  │  - Decompose into steps                           │ │
│  │  - Order dependencies                             │ │
│  │  - Apply preferences                              │ │
│  └──────────────────┬─────────────────────────────────┘ │
│                     │                                    │
│      ┌──────────────┼──────────────┬─────────────┐      │
│      │              │              │             │      │
│      ▼              ▼              ▼             ▼      │
│  ┌────────┐ ┌──────────┐ ┌─────────────┐ ┌──────────┐  │
│  │Calendar│ │  Email   │ │ Documents   │ │ Shopping │  │
│  │Service │ │  Service │ │  Service    │ │ Service  │  │
│  └────────┘ └──────────┘ └─────────────┘ └──────────┘  │
│      │              │              │             │      │
│      └──────────────┼──────────────┴─────────────┘      │
│                     │                                    │
│                     ▼                                    │
│  ┌────────────────────────────────────────────────────┐ │
│  │  Learning & Adaptation                           │ │
│  │  - Preference extraction                          │ │
│  │  - Interaction patterns                           │ │
│  │  - Feedback incorporation                         │ │
│  └────────────────────────────────────────────────────┘ │
│                                                          │
└─────────────────────────────────────────────────────────┘
```

### Service Abstraction

```python
class ServiceAdapter:
    """Abstract interface for integrating services"""
    
    async def execute_action(self, action: Dict) -> Dict:
        """
        Execute action against external service
        
        Common interface for all services
        """
        
        service_type = action['service']
        
        # Route to appropriate service
        if service_type == 'email':
            return await self.email_adapter.execute(action)
        elif service_type == 'calendar':
            return await self.calendar_adapter.execute(action)
        elif service_type == 'documents':
            return await self.docs_adapter.execute(action)
        elif service_type == 'search':
            return await self.search_adapter.execute(action)
            
    async def retry_with_fallback(self, action: Dict, retries: int = 3):
        """
        Robust execution with fallback strategies
        """
        
        for attempt in range(retries):
            try:
                return await self.execute_action(action)
            except ServiceUnavailable:
                if attempt < retries - 1:
                    await asyncio.sleep(2 ** attempt)  # Exponential backoff
                else:
                    # Fallback to cached data or offline mode
                    return self._get_fallback(action)
```

## Learning from Interactions

### Feedback Loop

```python
class InteractionLearning:
    """Learn and improve from every interaction"""
    
    async def learn_from_feedback(self, interaction: Dict, feedback: str):
        """
        User feedback: "Actually, I prefer Gmail over Outlook"
        
        Update preferences and future behavior
        """
        
        # Extract preference from feedback
        preference = await self.preference_extractor.extract_preference({
            'text': feedback,
            'interaction_id': interaction['id']
        })
        
        # Update user model
        await self.user_model.add_preference(preference)
        
        # Adjust future decisions
        await self.policy_updater.update_decision_policy(preference)
        
        # Log for improvement metrics
        await self.logging.log_feedback(interaction['id'], feedback, preference)
        
    async def analyze_success_patterns(self):
        """
        Periodically analyze what worked/didn't work
        """
        
        # Gather interaction data
        recent_interactions = await self.db.get_interactions(
            user_id=self.user_id,
            days=30
        )
        
        # Analyze patterns
        analysis = {
            'successful_tasks': [],
            'failed_tasks': [],
            'user_preferences_strengthened': [],
            'improvements_needed': []
        }
        
        for interaction in recent_interactions:
            if interaction['success']:
                analysis['successful_tasks'].append(interaction)
            else:
                analysis['failed_tasks'].append(interaction)
                
        # Generate improvement recommendations
        recommendations = await self.improvement_recommender.recommend(analysis)
        
        return {
            'analysis': analysis,
            'recommendations': recommendations
        }
```

## Key Takeaways

### Core Architecture Principles
✓ **Hierarchical Memory**: Working → Short-term → Long-term
✓ **Preference Learning**: Extract and apply user preferences
✓ **Task Decomposition**: Break complex requests into steps
✓ **Service Abstraction**: Unified interface to multiple services
✓ **Error Recovery**: Graceful degradation and fallbacks
✓ **Continuous Learning**: Improve from every interaction

### Design Patterns
1. **Context Window Optimization**: Include only relevant information
2. **Preference-Driven Defaults**: Apply learned preferences automatically
3. **Clarification Strategy**: Ask smart questions, not dumb ones
4. **Multi-step Execution**: Plan before executing
5. **Fallback Strategies**: Have plan B, C, D ready

### Challenges Addressed
- Long-term context retention
- Preference consistency and updates
- Service integration complexity
- Ambiguity resolution
- Learning from implicit feedback
- Personalization at scale

---

**Module 11 Complete** | OpenClaw demonstrates a full-featured personal assistant with memory, preferences, and multi-service integration.
