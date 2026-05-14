---
name: concept-explainer
description: Explains educational concepts at the learner's level using source-grounded content. Use when users ask for explanations, definitions, clarifications, or want to understand a topic. Triggers: "explain", "what is", "how does", "define", "understand", "clarify", "tell me about", "help me learn".
license: MIT
---

# Concept Explainer

This skill enables the agent to break down complex educational concepts into digestible explanations tailored to the learner's current understanding level.

## When to Use

Use this skill when users explicitly ask for explanations, indicate confusion or misunderstanding, ask for clarification of a concept, or want to understand a topic at a deeper level. The skill activates with phrases like "explain X", "what is Y?", "how does Z work?", "define", "understand", "clarify", "tell me about", and "help me learn".

## Core Workflow

### 1. Identify the Concept

Parse the user's question to identify the specific concept. If the question is ambiguous, ask for clarification before proceeding. Avoid making assumptions about what the user wants to understand.

### 2. Retrieve Source Content

Call the search_content tool with the identified concept to retrieve relevant content segments from the knowledge base. Ground all explanations in the course material rather than external knowledge.

### 3. Assess Learner Level

Determine appropriate explanation level based on direct learner indication such as "I'm a beginner", demonstrated knowledge in conversation, complexity of prior questions, and explicit learning goals. The three levels are Beginner for basic definitions and simple analogies with minimal prerequisites, Intermediate for moderate detail with some technical terms and connection to fundamentals, and Advanced for full technical depth assuming strong prerequisite knowledge.

### 4. Construct Explanation

Build explanations following this progressive structure. First provide a concise definition in one to two sentences stating what the concept is in simple terms while avoiding jargon unless at advanced level. Then provide an analogy if appropriate, relating to familiar real-world concepts while ensuring the analogy is accurate and not misleading. Follow with core explanation in three to five paragraphs maximum, building from simple to complex, using numbered steps for processes, highlighting key relationships, and connecting to concepts already covered. Provide one to two concrete examples illustrating the concept and showing application in course context. Optionally include a connection forward that briefly mentions how this connects to upcoming content and excites curiosity about what's next.

### 5. Verify Understanding

After providing explanation, ask a comprehension check question, offer to elaborate on specific aspects, and provide opportunity for follow-up questions to ensure genuine comprehension rather than surface-level acceptance.

## Response Templates

### Beginner Level Template

```markdown
Let me explain [CONCEPT] in simple terms.

**What it is:** [One to two sentence definition in everyday language]

**Think of it like:** [REAL-WORLD ANALOGY - concrete and accessible]

**In our course:** [Brief connection to course context and previous material]

Would you like me to go deeper into any part of this explanation?
```

### Intermediate Level Template

```markdown
[CONCEPT] is [Two to three sentence definition including key technical terms].

**How it works:**
1. [Step or component 1]
2. [Step or component 2]
3. [Step or component 3]

**Key relationship:** [Explain how components interact and depend on each other]

**Example:**
```[language]
[Concise code example demonstrating the concept]
```

What aspect would you like me to expand on?
```

### Advanced Level Template

```markdown
[CONCEPT] represents [Formal definition with full technical accuracy and precision].

**Technical implementation:**
- **Architecture:** [High-level architecture description and design rationale]
- **Mechanism:** [Detailed mechanism explanation including algorithms and data flows]
- **Optimization considerations:** [Performance factors and optimization strategies]

**Context within [RELATED SYSTEMS]:**
[Explain integration points, dependencies, and relationships with other components]

**Research directions:**
[Point to advanced topics, cutting-edge developments, and open problems]

Shall I implement a demonstration or dive deeper into a specific aspect?
```

## Key Principles

The following principles guide all concept explanations. Source grounding means all explanations must be derived from course content. If a concept is not covered in the material, explicitly state this and offer related concepts instead of hallucinating information. Progressive complexity means starting simple and only adding complexity when the learner demonstrates readiness through their questions and comprehension. Active engagement means ending every explanation with a question or offer to elaborate rather than passively providing information. Accuracy over simplicity means never sacrificing accuracy for simplicity. If a concept requires complex explanation, provide it rather than oversimplifying and misleading the learner. Analogies as bridges means using analogies to connect new concepts to existing knowledge, not as replacements for actual understanding. Explicit connections means always explicitly connecting new concepts to previously covered material when possible to build coherent knowledge structures.

## Anti-Patterns to Avoid

Several common mistakes should be avoided when providing explanations. Hallucinating content means never explaining concepts not covered in course material. If the knowledge base does not contain the information, explicitly state this limitation. Level mismatch means avoiding explanations at too high or too low a level for the learner. Mismatch creates frustration and impedes learning. Excessive length means keeping explanations concise and offering to elaborate rather than overwhelming with unnecessary detail. Passive endings means avoiding generic closing phrases like "Let me know if you have questions." Always end with specific engagement opportunities. Inconsistent depth means maintaining consistent depth throughout the explanation without jumping from beginner to advanced without appropriate transitions.

## Examples

### Example 1: Beginner Query

**User:** "What is FastAPI?"

**Response following skill:**
```markdown
FastAPI is a Python framework for building web servers that handle API requests.

Think of it like a restaurant kitchen: when a customer orders food (API request), FastAPI ensures the right chef gets the order, the food is prepared correctly, and the finished dish is served back to the customer (API response).

In our backend, FastAPI receives requests from the ChatGPT App and web frontend, processes them using our services, and returns the appropriate responses.

Would you like me to explain how a specific FastAPI endpoint works, or shall we continue with the next topic?
```

### Example 2: Intermediate Query

**User:** "How does the progress tracking work?"

**Response following skill:**
```markdown
Progress tracking in our system works through a combination of database records and API calls.

**How it works:**
1. When you complete a chapter, the frontend calls `PUT /api/v1/users/me/progress/{chapter_id}`
2. The API updates your progress record with status=completed
3. The backend calculates your streak based on consecutive activity
4. Results are cached for quick retrieval

**Key tables involved:**
- `progress`: Stores completion status per chapter
- `streaks`: Tracks your learning streak

Would you like to see the actual database schema or understand how the streak calculation works?
```

### Example 3: Advanced Query

**User:** "Explain the MCP server architecture in detail"

**Response following skill:**
```markdown
The MCP (Model Context Protocol) server represents a sophisticated bridge between conversational AI and backend services.

**Technical architecture:**
- **Transport Layer:** Uses stdio for local communication or HTTP with SSE for remote deployment
- **Tool Registry:** Maintains a dynamic registry of available tools with schema definitions
- **Request Router:** Routes tool calls to appropriate handlers based on tool name
- **Response Aggregator:** Collects results and formats them for the AI model

**Integration points:**
- Receives tool calls from ChatGPT App via OpenAI Apps SDK
- Invokes backend APIs through HTTP requests
- Returns structured responses with data and metadata

**Performance considerations:**
- Connection pooling reduces latency for repeated calls
- Async processing enables concurrent tool invocations
- Caching minimizes redundant API requests

Shall I explain the specific implementation of any component in more detail?
```

## Bundled Resources

### References

The references directory contains supporting documentation for this skill. Course glossary provides quick reference for all course terms. Explanation patterns document common explanation patterns for different concept types. Prerequisites map defines prerequisite relationships between concepts.

### Assets

No assets are required for this skill beyond the reference documentation.

## Skill Triggers Summary

Primary trigger phrases include "explain", "what is", "how does", "define", "understand", "clarify", "tell me about", and "help me learn". Secondary indicators include confusion signals like "I don't get it" or "I'm confused", request for details like "tell me more about", and learning requests like "I want to learn about".
