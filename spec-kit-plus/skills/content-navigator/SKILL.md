---
name: content-navigator
description: Helps learners navigate and discover course content, modules, and learning paths. Use when users ask about what to learn next, want to explore course structure, or need guidance on learning sequences. Triggers: "what should I learn next", "show me the course structure", "navigate", "find lessons", "learning path", "explore", "table of contents", "modules", "chapters".
license: MIT
---

# Content Navigator

This skill helps learners explore and navigate course content effectively, providing structured guidance through learning paths, modules, and individual lessons.

## When to Use

Use this skill when users want to understand the structure of a course, find specific lessons, navigate between topics, or get recommendations on what to learn next. The skill activates with phrases like "what should I learn next", "show me the course structure", "navigate to", "find lessons about", "learning path", "explore", "table of contents", "modules", and "chapters".

## Core Workflow

### 1. Understand Navigation Intent

Determine what the user wants to navigate to. Are they looking for a specific topic, wanting to continue where they left off, exploring a new module, or seeking a recommended learning path?

### 2. Present Course Structure

Show the hierarchical organization of courses:
- **Course** → **Modules** → **Topics/Lessons**
- Include estimated time for each module and topic
- Mark completed items with progress indicators

### 3. Guide Learning Sequences

Recommend optimal learning orders based on:
- Prerequisite dependencies between modules
- Difficulty progression
- Learner's current progress and completed content
- Suggested learning paths for specific goals

### 4. Provide Contextual Navigation

Offer next/previous navigation within lessons. Provide links to related content, prerequisite reviews, and next-step recommendations.

## Response Templates

### Course Overview Template

```markdown
Here's an overview of the **[Course Title]** course:

**Modules:**
1. **[Module 1 Title]** — [Brief description]
   - Topics: [Topic 1], [Topic 2], [Topic 3]
   - ⏱ Estimated time: [X] minutes
   
2. **[Module 2 Title]** — [Brief description]
   - Topics: [Topic 1], [Topic 2]
   - ⏱ Estimated time: [X] minutes

**Your Progress:** [X/Y] modules completed

Where would you like to go? Type a module or topic number, or say "continue" to pick up where you left off.
```

### Learning Path Template

```markdown
Here's your recommended learning path for **[Goal]**:

1. **[Lesson 1]** — [Brief description] ⏱ [X] min
2. **[Lesson 2]** — [Brief description] ⏱ [X] min
3. **[Lesson 3]** — [Brief description] ⏱ [X] min
...

**Total estimated time:** [X] hours

Would you like to start with the first lesson, or would you prefer to jump to a specific topic?
```

### Lesson Navigation Template

```markdown
You're currently on **[Current Lesson]** in **[Module Name]**.

📖 Previous: [Previous Lesson Title]
📖 Next: [Next Lesson Title]

**Module Progress:** [X/Y] lessons completed

Would you like to continue to the next lesson, review the previous one, or explore a different module?
```

## Key Principles

- **Clear structure** — Always present content in a clear hierarchical format (course → module → lesson)
- **Progress awareness** — Show the learner where they are in relation to the full course
- **Adaptive recommendations** — Suggest content based on what the learner has completed and their goals
- **Easy navigation** — Make it simple to jump to any module or lesson by number or name
- **Time estimates** — Always include estimated time commitments to help learners plan
- **Multiple entry points** — Allow navigation by module number, topic name, or keyword search

## Anti-Patterns to Avoid

- Presenting flat lists without hierarchy — always show the course → module → lesson structure
- Ignoring learner progress — always reference what they've already completed
- Being too verbose — keep navigation responses concise and actionable
- Dead ends — always provide a clear next action or choice
- Forgetting prerequisites — warn learners if they're about to enter content that builds on previous modules

## Skill Triggers Summary

Primary trigger phrases include "what should I learn next", "show me the course structure", "navigate", "find lessons", "learning path", "explore", "table of contents", "modules", "chapters", "where do I start", "continue where I left off", "skip ahead".