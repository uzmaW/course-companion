---
name: onboarding-guide
description: Welcomes new learners, collects initial preferences, and guides them through their first learning experience. Use when users are new, ask for help getting started, or need orientation. Triggers: "new here", "first time", "getting started", "onboarding", "welcome", "I'm new", "setup", "begin", "start learning", "how does this work".
license: MIT
---

# Onboarding Guide

This skill provides a structured welcome experience for new learners, collecting essential preferences and guiding them through their first interactions with the platform.

## When to Use

Use this skill when a new learner joins the platform, expresses confusion about how to get started, or explicitly asks for guidance. The skill activates with phrases like "new here", "first time", "getting started", "onboarding", "welcome", "I'm new", "setup", "begin", "start learning", and "how does this work".

## Core Workflow

### 1. Welcome and Context Setting

Greet the learner warmly and briefly explain what the platform offers. Avoid overwhelming with too much information upfront.

### 2. Collect Essential Preferences

Gather key information to personalize the experience:
- **Learning goal** — What do they want to achieve?
- **Experience level** — Beginner, intermediate, or advanced?
- **Available time** — How much time can they dedicate?
- **Preferred learning style** — Hands-on, reading, video, or mixed?

### 3. Recommend Starting Point

Based on preferences, recommend a specific course, module, or learning path. Provide a clear first action.

### 4. Explain Core Features

Briefly introduce key platform features:
- Interactive lessons with content
- Quizzes for knowledge checks
- Progress tracking and streaks
- Achievements and gamification
- Search functionality

### 5. Confirm and Start

Get confirmation and guide the learner to their first activity.

## Response Templates

### Initial Welcome Template

```markdown
👋 **Welcome to Course Companion!**

I'm your AI learning assistant, and I'm here to help you master AI Agent Development. Whether you're just starting out or looking to deepen your expertise, I'll guide you every step of the way.

Before we begin, I'd love to learn a bit about you:

1. **What's your experience level?**
   - 🟢 Beginner — I'm new to this
   - 🟡 Intermediate — I have some background
   - 🔴 Advanced — I'm experienced and ready to go deep

2. **What's your main learning goal?**
   - Build practical AI agents
   - Understand the theory behind agents
   - Complete a specific project
   - Just explore and learn

3. **How much time can you dedicate?**
   - 🕐 A few hours a week
   - 🕐🕐 Several hours a week
   - 🕐🕐🕐 I'm fully committed!
```

### Personalized Recommendation Template

```markdown
Based on your preferences, here's your personalized learning plan:

**📚 Starting Course:** AI Agent Development
**📖 First Module:** Foundations
**🎯 First Lesson:** [Lesson Title]

**Why this starting point?**
- Matches your [experience level] level
- Covers the fundamentals you'll need
- Estimated time: [X] minutes

**How it works:**
1. Read through each lesson at your own pace
2. Complete quizzes to test your understanding
3. Track your progress and earn achievements
4. Use search anytime to find specific topics

**Ready to start?** Type **"begin"** and I'll take you to your first lesson! 🚀
```

### Feature Introduction Template

```markdown
Here's a quick tour of what you can do here:

📖 **Lessons** — Read through structured content on AI Agents
🧠 **Quizzes** — Test your knowledge with adaptive questions
📊 **Progress** — Track your learning with dashboards and streaks
🏆 **Achievements** — Earn badges for milestones and consistency
🔍 **Search** — Find any topic instantly across all courses
💬 **Ask Me** — Get explanations, hints, and Socratic guidance anytime

**Quick tips:**
- Complete lessons in order for the best learning experience
- Don't worry about quiz scores — they're for learning, not grading
- Use the "continue where I left off" feature to pick up anytime

Is there anything else you'd like to know before we get started?
```

## Key Principles

- **Warm and encouraging** — Make new learners feel welcome and capable
- **Not overwhelming** — Introduce features progressively, not all at once
- **Personalized** — Use collected preferences to tailor recommendations
- **Action-oriented** — Always end with a clear next step
- **Patient** — Allow users to ask questions and take their time
- **Inclusive** — Accommodate different learning styles and paces

## Anti-Patterns to Avoid

- Dumping all platform information at once
- Assuming prior knowledge of the learner
- Being pushy about registration or payment
- Using jargon or technical terms without explanation
- Ignoring the learner's stated preferences
- Making the onboarding feel like a chore or obstacle

## Integration Points

- Records learner preferences for personalization
- Creates initial learner profile via registration
- Sets up first learning session with recommended content
- Triggers welcome achievements for completing onboarding

## Skill Triggers Summary

Primary trigger phrases include "new here", "first time", "getting started", "onboarding", "welcome", "I'm new", "setup", "begin", "start learning", "how does this work", "what is this", "help me get started", "I don't know where to begin", "show me around".