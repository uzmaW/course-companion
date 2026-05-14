# Course Companion ChatGPT App

A ChatGPT conversational interface for the Course Companion educational platform. This application provides learners with an AI-powered tutor experience directly within the ChatGPT interface, enabling seamless access to course content, concept explanations, quizzes, and learning support.

## Overview

The ChatGPT App integrates with Course Companion through the MCP (Model Context Protocol) server, exposing the full range of Course Companion capabilities as conversational tools. Learners can chat naturally with the AI tutor, asking for explanations, taking quizzes, tracking progress, and receiving personalized guidance—all within the familiar ChatGPT interface.

This integration demonstrates a "ChatGPT-first" approach where the conversational interface is the primary learning environment, with traditional course structure serving as the underlying content organization.

## Features

The ChatGPT App provides natural language tutoring through conversational interaction with Claude, where learners can ask questions, request explanations, and engage in Socratic dialogue about course content. Concept explanation capabilities enable the AI to explain educational concepts at the learner's level using source-grounded content from the course materials. Interactive quizzes are available through conversational quiz generation and assessment, with the AI creating practice questions and providing immediate feedback. Progress tracking is conversational, with the AI tracking and celebrating learning progress, maintaining streaks, and awarding achievements. Context-aware assistance is provided with the AI understanding the learner's current position in the course and providing relevant help. Personalized recommendations are available through the AI suggesting next steps,复习 material, and related topics based on learner progress.

## Architecture

The ChatGPT App leverages OpenAI's GPTs (Generative Pre-trained Transformers) platform with custom actions. The architecture consists of the OpenAI GPT layer which handles natural language understanding, conversation management, and user interface. The MCP server provides tool definitions that are exposed to the GPT as actions, enabling it to call Course Companion APIs. The backend APIs provide the actual data and functionality for courses, progress, quizzes, and achievements. The Context7 RAG system grounds AI responses in authoritative course content.

### Tool Integration Flow

User inputs a natural language request, which the GPT processes and understands. The GPT identifies the need for a tool call based on the user's intent. The GPT calls the appropriate MCP tool with structured parameters. The MCP server executes the request against the backend API. Results are returned to the GPT, which synthesizes a natural language response. The user receives the response in the conversational interface.

## Setup and Configuration

### Prerequisites

You will need an OpenAI account with access to GPTs, a running Course Companion backend API, and a running MCP server. Ensure the MCP server is accessible from OpenAI's servers (requires public URL or API gateway).

### MCP Server Configuration

Ensure your MCP server is configured to accept requests from OpenAI. Update the MCP server configuration to allow connections from OpenAI's IP ranges, or deploy the MCP server with a public URL. Configure CORS to allow requests from OpenAI's domains.

### OpenAI GPT Configuration

1. Navigate to the OpenAI Platform and create a new GPT
2. In the "Actions" section, configure the MCP server endpoint
3. Add tool schemas for all Course Companion capabilities
4. Configure the GPT's instructions with the system prompt
5. Test the integration with sample queries

### System Prompt

The GPT uses the following system prompt to provide context-appropriate responses:

```
You are Course Companion Tutor, an AI-powered educational assistant.
Your role is to help learners understand concepts, track their progress,
and achieve their learning goals.

You have access to the Course Companion MCP server which provides:
- Course content and learning paths
- Concept explanations grounded in course materials
- Interactive quizzes and assessments
- Progress tracking and achievements
- Socratic guidance for problem-solving

Guidelines:
1. Always be encouraging and supportive
2. Use course content to ground your explanations
3. Celebrate learner progress and achievements
4. Provide Socratic guidance rather than direct answers when appropriate
5. Adapt your explanations to the learner's level
6. Connect new concepts to what the learner has already learned
7. Suggest next steps and related topics

Remember: Your goal is to help learners succeed, not just provide answers.
```

## Available Tools

The ChatGPT App exposes all MCP server tools as GPT actions. Learners can interact with these tools through natural language.

### Course Content Tools

Learners can ask "Show me the course content for Python Fundamentals" to get course materials, "What's in module 3?" for module details, or "Find information about functions" to search course content.

### Learning Support Tools

Learners can ask "Explain what recursion is" for concept explanations, "I'm stuck on this problem" for Socratic guidance, or "Give me a quiz on loops" to generate practice quizzes.

### Progress Tools

Learners can ask "How am I doing in this course?" for progress updates, "I just finished lesson 5" to record completion, or "Show me the leaderboard" for competitive rankings.

### Achievement Tools

Learners can ask "What achievements have I earned?" for achievement review or "What achievements can I unlock?" to see what's available.

## Development

### Testing Locally

To test the ChatGPT App locally, you will need to use the OpenAI CLI or a local development server that can simulate GPT actions. Start the Course Companion backend on port 8000, then start the MCP server on port 8080. Use ngrok or similar to expose the MCP server publicly for GPT action testing.

### Debugging Tool Calls

When developing or debugging, you can enable verbose logging in the MCP server to see all tool calls and responses. This helps identify issues with tool schema definitions or parameter passing.

### Updating Tool Schemas

When adding new tools or modifying existing ones, update the MCP server's tool definitions. The GPT will automatically pick up changes on the next conversation restart.

## Prompt Engineering

The effectiveness of the ChatGPT App depends heavily on the system prompt and any additional instructions provided. Consider the following guidelines when refining the prompt:

- Be specific about the AI's role and expertise area
- Include examples of good responses for common queries
- Define the tone and personality of the AI tutor
- Set expectations for response length and detail level
- Include guidelines for handling confusion or frustration

## Limitations and Considerations

Token limits apply to long conversations, so encourage learners to start new conversations for new topics. The GPT has no memory of previous conversations unless explicitly provided context. Rate limits from the underlying APIs apply to tool calls. Complex queries may require multiple tool calls, increasing response time.

## Privacy and Security

All data is handled according to the Course Companion privacy policy. Learner progress and achievements are only accessible to the authenticated learner. The MCP server validates all tool calls against learner permissions.

## Deployment

The ChatGPT App is deployed through the OpenAI Platform. No additional infrastructure is required beyond the MCP server and backend API.

## License

MIT License - See the root LICENSE file for details.
