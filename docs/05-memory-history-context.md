# 5. Memory, History and Context

| | What it is | Lasts |
|--|------------|-------|
| **Context** | Everything the model sees in this one call | One call |
| **History** | The full record of one chat | One conversation |
| **Memory** | What we remember about a user | Across conversations |
| **Knowledge** | Company documents ([RAG](./06-rag.md)) | Until updated |

## History

With a hosted agent on the **Responses** protocol, Foundry stores it for you. Your app reuses one conversation ID.

| Foundry setup | Stored in | Kept |
|---------------|-----------|------|
| **Basic** | Cosmos DB run by Microsoft | 60 days |
| **Standard** | Your own Cosmos DB | 60 days by default, you can change it |

With the **Invocations** protocol, you store it yourself.

**Conversation is not session:** a conversation holds messages. A session is the container and its files.

## Memory (preview in Foundry)

| Type | Example |
|------|---------|
| **User profile** | "Prefers answers in Hindi" |
| **Chat summary** | "Last week they asked about VPN" |
| **Procedural** | Steps that worked before |

Keep it separate per user, set an expiry, and let users delete it. Many agents don't need memory at all.

## Context: what to put in, and in what order

1. Instructions and tools (never change, so they get cached)
2. User profile and chat summary
3. Search results
4. The current question, **last**

**Less is better.** Models miss details in the middle of long input.

| Too long? | Do this |
|-----------|---------|
| Old messages | Summarize them, keep the last few in full |
| Search results | Top 5, not 20 |
| Tool results | Keep only the fields you need |

## What goes wrong

- One user's memory shown to another
- Saving a wrong fact and repeating it forever
- Sending the whole history every time: slow and expensive

> **Say:** "Foundry keeps the conversation. I'd add long-term memory only if the user really benefits from being remembered."
