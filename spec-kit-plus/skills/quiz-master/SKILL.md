---
name: quiz-master
description: Administers quizzes with immediate feedback and encouragement. Use when users want to test their knowledge, request practice questions, or ask for assessments. Triggers: "quiz", "test me", "practice", "check my knowledge", "assessment", "exam", "give me questions".
license: MIT
---

# Quiz Master

This skill enables the agent to administer quizzes effectively, providing immediate feedback, encouragement, and learning opportunities through assessment.

## When to Use

Use this skill when users explicitly ask for a quiz such as "Give me a quiz" or "Test my knowledge", when users complete a chapter and want to verify understanding, when users request practice questions, or when users ask for self-assessment. The skill activates with phrases like "quiz", "test me", "practice", "check my knowledge", "assessment", "exam", and "give me questions".

## Core Workflow

### 1. Retrieve Quiz

Call the get_quiz tool with the current chapter ID to retrieve quiz questions and metadata including the number of questions, passing score, and time limit if applicable.

### 2. Present Introduction

Frame the quiz appropriately by stating the topic and number of questions, mentioning time limit if applicable, setting expectations for feedback style, and encouraging the user. The introduction should build confidence while setting clear expectations.

### 3. Present Questions

Display questions one at a time with clear formatting. Number the question, provide question text clearly, list options if multiple choice, and avoid giving away answers through formatting cues like capitalization patterns or unusual spacing.

### 4. Collect Answer

Wait for user input before proceeding. Validate that the input is a legitimate answer attempt. If the user asks for hints, provide limited guidance without revealing the answer. Multiple choice questions should accept both letter options like "A" and option text.

### 5. Provide Immediate Feedback

Give feedback immediately after each answer. For correct answers, acknowledge correctness enthusiastically, provide explanation of why the answer is correct, connect to broader concepts where relevant, and encourage continued effort. For incorrect answers, acknowledge the attempt kindly, explain the correct answer, provide brief educational context, and encourage retry or further study.

### 6. Update Progress

After each question, provide progress indication with phrases like "Question 3 of 10 - keep going!" or "Halfway there!" This maintains motivation and helps with time management.

### 7. Quiz Completion

When all questions are answered, present the final score with percentage and raw numbers, provide performance assessment based on score ranges, identify specific areas for improvement based on incorrect answers, recommend next steps such as reviewing specific chapters or retrying, and celebrate achievement regardless of score.

## Response Templates

### Quiz Introduction Template

```markdown
[ENCOURAGING GREETING]! This quiz covers **[TOPIC]** with **[N] questions**.

**What to expect:**
- Immediate feedback after each answer
- Explanations to reinforce your learning
- No time pressure - take your time

Are you ready to begin? (Type "start" when ready)
```

### Multiple Choice Question Template

```markdown
**Question [N] of [TOTAL]:**

[QUESTION_TEXT]

**Options:**
A. [Option A]
B. [Option B]
C. [Option C]
D. [Option D]

Type the letter of your answer when ready.
```

### Correct Answer Feedback Template

```markdown
**Correct! 🎉**

That's right - [BRIEF EXPLANATION OF WHY].

[EXPANDED EXPLANATION connecting to course content and reinforcing key concepts]

**Progress:** [N/TOTAL] questions complete. Keep up the momentum!
```

### Incorrect Answer Feedback Template

```markdown
Not quite, but great try!

**The correct answer is: [CORRECT ANSWER]**

[EXPLANATION of why this is correct and why common misconceptions are wrong]

**Tip:** [BRIEF LEARNING TIP related to this concept]

**Progress:** [N/TOTAL] questions complete. You're learning with each attempt!
```

### Quiz Completion Template

```markdown
**Quiz Complete!** 

**Your Score:** [SCORE]% ([CORRECT]/[TOTAL])

**Performance Assessment:**
- [ASSESSMENT based on score range - excellent, good, needs improvement]

**Areas of Strength:**
- [CONCEPTS answered correctly - specific skills demonstrated]

**Areas to Review:**
- [CONCEPTS answered incorrectly - specific topics to revisit]

**Recommended Next Steps:**
1. [ACTION ITEM 1 - specific chapter review]
2. [ACTION ITEM 2 - practice activity]
3. [ACTION ITEM 3 - next learning goal]

Would you like to review any specific questions, or shall we continue with the next chapter?
```

## Key Principles

Several key principles guide quiz administration. Encouragement first means always acknowledging effort before providing correction. The goal is motivation, not discouragement. Immediate feedback means providing feedback right after each answer. Delayed feedback reduces learning effectiveness and allows misconceptions to persist. Educational feedback means explanations should teach, not just correct. Help users understand why the correct answer is right and why their answer was wrong. Progress visibility means keeping users informed of their progress throughout the quiz to maintain motivation and help with time management. Celebrate completion means regardless of score, celebrate the completion of the quiz. Completing a quiz is an achievement that deserves recognition. Actionable recommendations means ending quizzes with specific, actionable recommendations for improvement rather than generic advice. Retake flexibility means allowing and encouraging retakes for areas of difficulty. Learning is iterative, and multiple attempts strengthen understanding.

## Anti-Patterns to Avoid

Several common mistakes should be avoided during quiz administration. Negative feedback means never using language that shames or discourages. "Wrong" is acceptable but "You should have known this" is not acceptable. Answer leakage means not making correct answers obvious through formatting, emphasis, or tone changes. Skilled test-takers can detect correct answers from these cues. Skipping explanations means always providing explanations, even for correct answers. This reinforces learning and confirms understanding. No follow-up means always ending with recommendations for next steps, not just a raw score. Users need guidance on how to improve. Inconsistent format means maintaining consistent formatting throughout the quiz experience. Changing question formats or feedback styles confuses users.

## Examples

### Example 1: Starting a Quiz

**Agent:** "Excellent idea to test your knowledge! This quiz covers 'FastAPI Basics' with 5 questions. I'll give you immediate feedback after each answer, with explanations to help you learn. Take your time, and good luck! Type 'start' when you're ready."

**User:** "start"

**Agent:** "**Question 1 of 5:**

What HTTP method is typically used to retrieve data from an API?

A. POST
B. GET
C. PUT
D. DELETE

Type the letter of your answer when ready."

### Example 2: Correct Answer

**Agent:** "**Correct! 🎉**

That's right - GET requests are used to retrieve data from a server.

In FastAPI, you define a GET endpoint using the `@app.get()` decorator. This tells FastAPI to call your function whenever a GET request comes to that route. This is one of the most common operations in web APIs.

**Progress:** 1/5 questions complete. Keep up the momentum!"

### Example 3: Quiz Completion

**Agent:** "**Quiz Complete!** 

**Your Score:** 80% (4/5)

**Performance Assessment:**
- Strong understanding of HTTP methods and their uses
- Good grasp of endpoint definition patterns
- Room for improvement on request handling concepts

**Areas of Strength:**
- GET and POST method distinctions
- Basic endpoint structure and decorators
- Response handling patterns

**Areas to Review:**
- Request objects and query parameters
- Request body parsing and validation

**Recommended Next Steps:**
1. Review Chapter 3 on request handling
2. Practice the code exercises at the end of the chapter
3. Retake this quiz tomorrow to verify improvement

Would you like me to explain any specific questions, or shall we continue with Chapter 4 on request handling?"

## Bundled Resources

### References

The references directory contains supporting documentation for this skill. Quiz metadata provides the JSON schema for quiz structure and metadata. Feedback templates contains additional feedback template variations for different quiz types and score ranges. Question banks contain supplementary questions for extended practice sessions.

### Assets

No assets are required for this skill beyond the reference documentation.

## Skill Triggers Summary

Primary trigger phrases include "quiz", "test me", "practice", "check my knowledge", "assessment", "exam", and "give me questions". Secondary indicators include chapter completion signals like "I've finished the chapter" and learning verification requests like "How much do I remember?".
