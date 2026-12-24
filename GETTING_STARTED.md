# 🚀 Getting Started with MAF Agent System

Welcome! This is a complete, production-ready Microsoft Agent Framework implementation with 8 specialized agents for the Agentic Design course.

---

## ⚡ 2-Minute Quick Start

### 1. Navigate to the agents directory
```bash
cd /Users/manas/sandbox/agentic_design/agents
```

### 2. Run the demo
```bash
python3 main_maf.py --demo
```

You'll see:
- All 8 agents initialize
- Demo requests to multiple agents
- System status and metrics

**That's it!** The system works.

---

## 📚 Documentation Guide

Read these files in order:

### 1. **README_MAF.md** (10 min read)
- Architecture overview
- 8 agent descriptions
- Complete usage examples
- Troubleshooting guide

### 2. **IMPLEMENTATION_GUIDE.md** (15 min read)
- Usage patterns
- Code customization
- Deployment options
- Quick reference

### 3. **MIGRATION_SUMMARY.md** (Optional deep dive)
- Architecture decisions
- Migration details
- Success criteria met

---

## 🎯 For Quick Understanding

### What is this?
A complete multi-agent system where:
- 8 specialized agents (one for each course module)
- Each agent has domain-specific expertise
- Agents can be queried independently
- System tracks requests and state
- Production-ready Azure integration

### How does it work?
```
Your Query → Agent Manager → Routes to Agent → Generates Response
```

### What can I do?
```python
from services import get_agent_manager
from agent_registry import AgentID

manager = get_agent_manager()
response = manager.route_request(
    AgentID.FUNDAMENTALS,
    "What is ReAct?"
)
print(response)
```

---

## 🧪 Try These Commands

### See the system work
```bash
python3 main_maf.py --demo
```

### Try the examples (7 different use cases)
```bash
python3 quickstart_examples.py
```

### Test a specific agent
```bash
python3 -c "
from services import get_agent_manager
from agent_registry import AgentID
manager = get_agent_manager()
print(manager.route_request(AgentID.FUNDAMENTALS, 'Hi'))
"
```

### Check what agents are available
```bash
python3 -c "
from agent_registry import list_module_agents
for agent in list_module_agents():
    print(f'{agent.module_number}. {agent.display_name}')
"
```

---

## 📂 Project Structure

```
agents/
├── 🎯 START HERE
│   ├── main_maf.py           ← Run this: python3 main_maf.py --demo
│   ├── quickstart_examples.py ← Or this: python3 quickstart_examples.py
│
├── 📖 READ THESE
│   ├── README_MAF.md          ← Complete guide
│   ├── IMPLEMENTATION_GUIDE.md ← Implementation patterns
│   └── MIGRATION_SUMMARY.md   ← Architecture details
│
├── 🏗️ CORE SYSTEM
│   ├── agent_registry.py      ← Central agent identities
│   ├── base_agent.py          ← MAF foundation class
│   ├── config/settings.py     ← Azure configuration
│   └── services/agent_manager.py ← Orchestration
│
├── 🤖 8 AGENTS (Modules 1-8)
│   ├── agents/fundamentals/
│   ├── agents/trustworthiness/
│   ├── agents/macrs/
│   ├── agents/eureka/
│   ├── agents/web_agents/
│   ├── agents/multimodal/
│   ├── agents/pipelines/
│   └── agents/applications/
```

---

## 💡 Key Concepts

### Agent Registry
Central place that lists all agents with their metadata:
- Agent ID (e.g., "agent-fundamentals")
- Display name and description
- Capabilities and tools
- Module number

### Base Agent
Foundation class that all agents inherit from:
- Loads system prompt from markdown files
- Manages tools and state
- Handles requests
- Tracks metrics

### Agent Manager
Orchestrates all agents:
- Initializes all 8 agents
- Routes requests to specific agents
- Tracks history and stats
- Provides monitoring

### Course Tools
Shared utilities for all agents:
- Search course materials
- Generate interview questions
- Build learning paths
- Create diagrams

---

## 🎓 For Interview Preparation

### Topics to Discuss

1. **MAF Architecture**
   - How the base class works
   - Tool definitions and execution
   - State management

2. **Multi-Agent System**
   - How 8 agents are organized
   - Request routing
   - Coordination patterns

3. **Azure Integration**
   - Configuration management
   - Key Vault integration
   - Production deployment

4. **Code Quality**
   - Clean architecture
   - Separation of concerns
   - Error handling

### Key Files to Reference

- **agent_registry.py** - Shows how agents are registered
- **base_agent.py** - Shows MAF patterns
- **services/agent_manager.py** - Shows orchestration
- **main_maf.py** - Shows entry point and CLI

---

## 🚀 To Show Off the System

### Demo 1: Running the System (30 seconds)
```bash
python3 main_maf.py --demo
```
Shows all agents initializing and responding.

### Demo 2: Running Examples (2 minutes)
```bash
python3 quickstart_examples.py
```
Shows 7 different use cases.

### Demo 3: Custom Query (1 minute)
```bash
python3 -c "
from services import get_agent_manager
from agent_registry import AgentID
m = get_agent_manager()
for agent_id in [AgentID.FUNDAMENTALS, AgentID.MACRS, AgentID.EUREKA]:
    r = m.route_request(agent_id, 'Tell me about yourself')
    print(f'{agent_id.value}: {r[:100]}...\n')
"
```

---

## ❓ Common Questions

**Q: How do I add a new agent?**
A: Create a new directory in `agents/`, write an `agent.py` file inheriting from `SpecializedAgent`, and add a `prompt.md` file.

**Q: How do I customize an agent?**
A: Edit the `prompt.md` file for behavior or the `agent.py` file for tools.

**Q: Can agents communicate?**
A: The foundation is there - agents can be registered as child agents for delegation.

**Q: Does it work without Azure?**
A: Yes! The system works in local development mode. Azure is optional for production.

**Q: Can I deploy this?**
A: Yes! See IMPLEMENTATION_GUIDE.md for Docker and Azure Container options.

---

## 📞 Support

### If something doesn't work:
1. Check README_MAF.md Troubleshooting section
2. Try running: `python3 main_maf.py --debug`
3. Check the logs in `./logs/`

### To understand the code:
1. Start with `base_agent.py` - foundation class
2. Look at one agent (e.g., `agents/fundamentals/agent.py`)
3. Review `services/agent_manager.py` - orchestration
4. Try `quickstart_examples.py` - see it in action

---

## ✨ What Makes This Special

✅ **Production-Ready**
- Professional code structure
- Error handling and logging
- Azure integration
- Comprehensive tests

✅ **Well-Designed**
- Clean architecture
- Clear separation of concerns
- Easy to extend
- Reusable patterns

✅ **Well-Documented**
- 3 complete guides
- Working examples
- API documentation
- Implementation patterns

✅ **Interview-Ready**
- Shows deep understanding
- Demonstrates best practices
- Explains design decisions
- Provides working demos

---

## 🎯 Next Steps

1. **Understand** (10 min)
   - Run: `python3 main_maf.py --demo`
   - Read: IMPLEMENTATION_GUIDE.md

2. **Explore** (20 min)
   - Try: `python3 quickstart_examples.py`
   - Review: `services/agent_manager.py`

3. **Customize** (30 min)
   - Add a new tool to an agent
   - Create a custom prompt
   - Modify agent behavior

4. **Present** (Ready now!)
   - Run the demo
   - Explain the architecture
   - Discuss design decisions

---

## 🏆 Summary

You have:
- ✅ 8 specialized agents (fully functional)
- ✅ Production-ready architecture
- ✅ Complete documentation
- ✅ Working examples
- ✅ Azure integration
- ✅ Interview-ready code

**Everything is ready to use!**

---

## 📄 Quick File Reference

| File | Purpose | Read Time |
|------|---------|-----------|
| README_MAF.md | Complete guide | 10 min |
| IMPLEMENTATION_GUIDE.md | Patterns & customization | 15 min |
| MIGRATION_SUMMARY.md | Architecture details | 10 min |
| quickstart_examples.py | 7 working examples | 5 min |
| main_maf.py | System entry point | 5 min |

---

**🚀 You're ready to go! Start with:**
```bash
python3 main_maf.py --demo
```

---

*Happy agenting! 🎉*
