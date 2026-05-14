# Course Content

This directory contains the course materials for the Course Companion educational platform. Content is organized by course, with each course containing modules and topics with structured educational content.

## Directory Structure

Each course is stored in its own directory following this structure:

```
course-content/
├── README.md                          # This file
├── python-fundamentals/               # Example course
│   ├── course.yaml                    # Course metadata
│   ├── modules/
│   │   ├── 01-introduction/
│   │   │   ├── module.yaml           # Module metadata
│   │   │   ├── topics/
│   │   │   │   ├── 01-what-is-python/
│   │   │   │   │   ├── topic.yaml
│   │   │   │   │   ├── content.md
│   │   │   │   │   └── examples/
│   │   │   │   │       └── code.py
│   │   │   │   └── 02-setting-up/
│   │   │   │       ├── topic.yaml
│   │   │   │       └── content.md
│   │   │   └── quizzes/
│   │   │       └── intro-quiz.yaml
│   │   ├── 02-variables/
│   │   └── 03-control-flow/
│   └── assets/
│       ├── python-logo.png
│       └── diagrams/
├── data-science/
│   └── ...
└── web-development/
    └── ...
```

## Course Metadata (course.yaml)

Each course must have a `course.yaml` file with the following structure:

```yaml
id: python-fundamentals
title: Python Fundamentals
description: Learn the basics of Python programming, from variables to functions.
difficulty: beginner
estimated_hours: 10
thumbnail_url: /images/python-fundamentals.png
tags:
  - python
  - programming
  - beginner
author: Course Companion Team
version: 1.0.0
created_at: 2024-01-01
updated_at: 2024-01-15
prerequisites: []
learning_objectives:
  - Understand basic Python syntax
  - Work with variables and data types
  - Write conditional statements and loops
  - Create and use functions
```

## Module Metadata (module.yaml)

Each module must have a `module.yaml` file:

```yaml
id: introduction
title: Introduction to Python
description: Getting started with Python programming language.
order_index: 1
estimated_minutes: 60
topics:
  - id: what-is-python
    title: What is Python?
    order_index: 1
  - id: setting-up
    title: Setting Up Your Environment
    order_index: 2
```

## Topic Metadata (topic.yaml)

Each topic must have a `topic.yaml` file:

```yaml
id: what-is-python
title: What is Python?
description: Introduction to Python and its key features.
order_index: 1
content_type: text
estimated_minutes: 15
prerequisites: []
learning_objectives:
  - Understand what Python is
  - Know the key features of Python
  - Understand Python's popularity and use cases
keywords:
  - python
  - programming language
  - interpreted language
```

## Content Format (content.md)

The main content uses Markdown with special directives for interactive elements:

```markdown
# What is Python?

Python is a **high-level**, *interpreted* programming language known for its
readability and simplicity.

## Key Features

1. **Easy to Learn**: Python's syntax is clean and intuitive
2. **Versatile**: Used in web development, data science, AI, and more
3. **Large Community**: Extensive libraries and support

## Why Python?

<info-box type="note">
Python is one of the most popular programming languages today.
</info-box>

## Code Example

<code-block language="python">
def greet(name):
    """Greet someone by name."""
    return f"Hello, {name}!"

print(greet("World"))
</code-block>

## Practice

<exercise id="first-program">
Write a program that prints "Hello, Course Companion!"
</exercise>

## Quiz

<quiz-ref id="intro-quiz">
Take the quiz to test your understanding.
</quiz-ref>
```

## Content Directives

### Info Boxes

```markdown
<info-box type="info">
Informational note for the learner.
</info-box>

<info-box type="warning">
Important warning or caution.
</info-box>

<info-box type="tip">
ful hint for the learner.
</info-box>

<info-box type="note">
Additional context or notes.
</info-box>
```

### Code Blocks

```markdown
<code-block language="python" filename="example.py">
def add(a, b):
    return a + b
</code-block>
```

### Interactive Elements

```markdown
<exercise id="exercise-1" difficulty="easy">
Your exercise description here.
</exercise>

<quiz-ref id="module-quiz">
Link to a quiz for this topic.
</quiz-ref>

<video id="intro-video" title="Introduction Video">
https://example.com/video.mp4
</video>
```

### Collapsible Content

```markdown
<details>
<summary>Click to expand</summary>
Hidden content here...
</details>
```

## Quiz Format (YAML)

Quizzes are defined in YAML format:

```yaml
id: intro-quiz
title: Introduction Quiz
description: Test your understanding of Python basics.
time_limit_minutes: 5
passing_score: 70
questions:
  - id: q1
    type: multiple_choice
    question: What is Python?
    options:
      - A: A snake
      - B: A programming language
      - C: A text editor
      - D: An operating system
    correct_answer: B
    explanation: Python is a high-level programming language.
    points: 10

  - id: q2
    type: true_false
    question: Python is an interpreted language.
    correct_answer: true
    explanation: Python executes code line by line through an interpreter.
    points: 10

  - id: q3
    type: multiple_select
    question: Which of these are Python features? (Select all that apply)
    options:
      - Easy to read
      - Platform independent
      - Compiled only
      - Large standard library
    correct_answer:
      - Easy to read
      - Platform independent
      - Large standard library
    explanation: Python is interpreted, not compiled.
    points: 15
```

## Asset Management

Static assets are stored in the `assets/` directory of each course:
- Images: `assets/images/`
- Diagrams: `assets/diagrams/`
- Videos: `assets/videos/`
- Code examples: `assets/code/`
- Documents: `assets/docs/`

Reference assets in content using relative paths:

```markdown
![Python Logo](../../assets/images/python-logo.png)
```

## Content Processing

The content processor handles:
- Parsing Markdown with custom directives
- Extracting and indexing content for search
- Generating learning path metadata
- Preparing content for Context7 RAG indexing

Run the content processor to update the search index:

```bash
python scripts/process_content.py --course python-fundamentals
```

## Best Practices

When creating course content, follow these guidelines:

Write clear learning objectives at the start of each topic. Use consistent formatting throughout the course. Include practical examples and code snippets. Provide real-world use cases and applications. Add quizzes and exercises to reinforce learning. Use visual aids like diagrams and screenshots. Keep paragraphs short and focused. Use active voice and second person ("you") for engagement.

## Version Control

Content changes should be versioned. Each course has a version number following semantic versioning (major.minor.patch). Update the version when making significant changes:

```yaml
version: 1.2.0  # Major changes to content, new modules
version: 1.1.5  # Minor fixes, improved explanations
version: 1.1.6  # Bug fixes, typos
```

## Quality Standards

All content must meet these quality standards:

Content accuracy is verified by subject matter experts. Readability should target grade 8 reading level. All code examples must be tested and working. Media must be optimized for web loading. Accessibility requirements include alt text for images and captions for videos. Links must be verified and point to stable resources.

## License

Course content is licensed under Creative Commons Attribution 4.0 International (CC BY 4.0).
