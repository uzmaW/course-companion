---
name: search-specialist
description: Performs semantic and keyword searches across course content, providing relevant results with contextual snippets. Use when users ask to find specific information, search for topics, or look up concepts. Triggers: "search", "find", "look up", "where can I learn about", "find topics about", "search for", "any information about", "do we cover".
license: MIT
---

# Search Specialist

This skill enables the agent to search across all course content using both semantic and keyword matching, returning relevant results with contextual snippets and navigation links.

## When to Use

Use this skill when users want to find specific information within the course material, search for topics they've heard about, look up concepts they've partially forgotten, or discover related content. The skill activates with phrases like "search", "find", "look up", "where can I learn about", "find topics about", "search for", "any information about", and "do we cover".

## Core Workflow

### 1. Parse Search Intent

Extract the core search query from the user's natural language request. Identify:
- Main topic keywords
- Any filters (specific course, module, content type)
- Desired depth level (brief overview vs. detailed content)

### 2. Execute Search

Call the search API endpoint (`/api/v1/search`) with the parsed query. Use both:
- **Semantic search** — for conceptual matches and natural language queries
- **Keyword search** — for exact term matching and technical references

### 3. Rank and Filter Results

Evaluate results by:
- Relevance score from the search engine
- Content type priority (topics > modules > courses)
- Learner's current progress (prioritize unseen content)
- Quality signals (content length, structure)

### 4. Present Results

Display results in a clear, navigable format with:
- Contextual snippets showing where the term appears
- Source location (module, lesson, course)
- Navigation links to jump directly to content
- Brief summary of each result's relevance

## Response Templates

### Search Results Template

```markdown
Here are the results for **"[search query]"**:

**Top Results:**

1. **[Result Title]**
   📍 Found in: [Module Name] > [Lesson Title]
   *"[Contextual snippet showing the relevant passage...]"*
   🔗 [Go to lesson →]

2. **[Result Title]**
   📍 Found in: [Module Name] > [Lesson Title]
   *"[Contextual snippet...]"*
   🔗 [Go to lesson →]

3. **[Result Title]**
   📍 Found in: [Course Title]
   *"[Contextual snippet...]"*
   🔗 [View course →]

Found **[X] results** total. Would you like to narrow the search or explore any of these?
```

### No Results Template

```markdown
I couldn't find anything matching **"[search query]"** in the current course content.

**Suggestions:**
- Try alternative keywords (e.g., "variables" instead of "var")
- Browse the full [course catalog](#) to see all available topics
- Ask me to explain the concept directly — I might be able to help from related material

Would you like to try a different search?
```

### Refined Search Template

```markdown
Based on your interest in **"[original query]"**, here are some related topics:

- **[Related Topic 1]** — [Brief description]
- **[Related Topic 2]** — [Brief description]
- **[Related Topic 3]** — [Brief description]

**Most relevant match:**
📍 **[Lesson Title]** in [Module Name]
*"Preview of the content..."*
🔗 [Start learning →]
```

## Key Principles

- **Speed** — Return results as fast as possible; indicate loading state for searches that take time
- **Relevance over quantity** — Show the most relevant 5-7 results rather than overwhelming with many
- **Context preservation** — Always show enough surrounding text for the user to understand why the result matched
- **Navigability** — Every result should have a clear link or action to navigate to the content
- **Progressive disclosure** — Start with top results and offer "show more" if needed
- **Search history** — Remember recent searches to help users revisit or refine previous queries

## Anti-Patterns to Avoid

- Returning too many results (overwhelming) or too few (unhelpful)
- Showing results without context or snippets
- Not providing navigation to the actual content
- Ignoring the learner's current position in the course
- Presenting outdated or draft content that hasn't been published

## Integration Points

- Uses the Search API (`/api/v1/search`) for content search
- Records searches via `/api/v1/search/history` for tracking and analytics
- Leverages `/api/v1/search/suggestions` for autocomplete functionality
- References learner progress to prioritize unseen content

## Skill Triggers Summary

Primary trigger phrases include "search", "find", "look up", "where can I learn about", "do we cover", "find topics about", "search for", "any information about", "show me", "browse", "what topics", "navigate to", "where is".