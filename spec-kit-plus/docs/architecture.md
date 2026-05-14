# Architecture Documentation

**Version:** 1.0.0  
**Context:** Panaversity Agent Factory Hackathon IV  
**Last Updated:** January 2026

## Table of Contents

1. [System Overview](#system-overview)
2. [Eight-Layer Architecture](#eight-layer-architecture)
3. [Dual-Frontend Design](#dual-frontend-design)
4. [Zero-Backend-LLM Philosophy](#zero-backend-llm-philosophy)
5. [Data Flow Architecture](#data-flow-architecture)
6. [Technology Stack](#technology-stack)
7. [Security Considerations](#security-considerations)

---

## System Overview

The Course Companion FTE implements the Agent Factory Architecture, a comprehensive system designed to enable sophisticated agentic behavior while maintaining operational simplicity and cost efficiency. The architecture follows the principle that specifications serve as the source of truth for agent behavior, enabling AI coding agents to implement the system from detailed documentation.

At its core, the system is a digital educational tutor that operates 24 hours a day, 7 days a week, serving as a tireless educational companion for learners worldwide. The digital full-time equivalent tutor is designed to work 168 hours per week at a fraction of the cost of human tutors, while maintaining consistency and quality through carefully crafted specifications, agent skills, and robust backend infrastructure.

The architecture applies the Agent Factory Architecture to education through several key innovations. General agents utilizing Claude Code manufacture custom agents using spec-driven development, where specifications serve as executable blueprints for agent behavior. Custom agents in the form of the digital FTE deliver tutoring at scale with enterprise-grade reliability, drawing from a library of predefined skills and capabilities. The dual frontend approach combines ChatGPT App for Phases 1 and 2 providing access to over 800 million users through a conversational interface, with Web App for Phase 3 delivering a full learning management dashboard with progress visualization and administrative features.

---

## Eight-Layer Architecture

The Agent Factory Architecture consists of eight distinct layers, each serving a specific purpose in the overall system. The layers are designed to be progressively introduced as the application evolves through its phases, allowing for incremental capability expansion while maintaining stability.

### Layer 0: Agent Sandbox (gVisor)

The Agent Sandbox provides secure execution environment for agent operations. This layer is introduced in Phase 2 and enhanced in Phase 3, ensuring that agent activities are contained and cannot affect the broader system. The sandbox uses gVisor technology to provide container-like isolation with enhanced security boundaries, protecting the host system from potentially malicious agent behaviors while allowing controlled interaction with external resources.

The sandbox implementation includes several security mechanisms. Process isolation ensures that agent processes cannot access resources outside their designated boundaries. Network filtering restricts outbound connections to only authorized endpoints. File system restrictions prevent agent processes from reading or writing to sensitive system directories. System call filtering blocks potentially dangerous system operations while allowing necessary functionality.

### Layer 1: Apache Kafka

Apache Kafka serves as the event backbone for the system, introduced in Phase 2 and required for Phase 3. Kafka provides reliable event streaming capabilities that enable loose coupling between system components, event sourcing for auditability and replay, and high-throughput message processing for scalability.

All significant system events are published to Kafka topics for downstream processing and analytics. User interactions including page views, quiz submissions, and progress updates are published to the user-events topic. Content access events are published to the content-events topic. System health and metrics are published to the monitoring topic. This event-driven architecture enables real-time analytics, audit trails, and system monitoring without impacting the core application performance.

### Layer 2: Dapr plus Workflows

Dapr (Distributed Application Runtime) plus Workflows provides infrastructure and durability for the application, introduced in Phase 2 and required in Phase 3. Dapr simplifies microservice development by providing built-in patterns for state management, service invocation, pub/sub messaging, and secret management.

The Dapr integration provides several key capabilities. State management enables consistent storage of application state across distributed components. Service invocation provides reliable communication between services with automatic retries and load balancing. Pub/sub messaging enables event-driven communication patterns. Secret management securely stores and retrieves sensitive configuration like API keys and connection strings. Workflows enable complex, long-running operations to be managed reliably with compensation mechanisms for failure recovery.

### Layer 3: FastAPI HTTP Interface plus A2A

FastAPI HTTP Interface plus A2A is the primary interface layer that is present in all phases. FastAPI provides the HTTP API surface for the backend, with automatic OpenAPI documentation and type validation. The A2A (Agent-to-Agent) protocol support enables multi-FTE collaboration in Phases 2 and 3, allowing specialized agents to work together on complex educational tasks.

The FastAPI implementation includes several key features. Automatic OpenAPI documentation generation provides interactive API exploration. Pydantic models ensure request and response validation. Async support enables high-concurrency handling. Dependency injection provides clean separation of concerns. Rate limiting protects against abuse and ensures fair resource allocation.

### Layer 4: OpenAI Agents SDK

OpenAI Agents SDK provides high-level orchestration for agent operations, introduced in Phase 2 and enhanced in Phase 3. This layer enables sophisticated agent behaviors including multi-step reasoning, tool use orchestration, and memory management.

The SDK abstraction simplifies common patterns in agent development, allowing focus on domain-specific logic rather than infrastructure concerns. The orchestration layer manages the lifecycle of agent conversations, handles context window management, and coordinates tool invocations across multiple agent interactions.

### Layer 5: Claude Agent SDK

Claude Agent SDK provides agentic execution capabilities, introduced in Phase 2 and required in Phase 3. This SDK enables more sophisticated agent behaviors including planning, reflection, and adaptive responses. When combined with the OpenAI Agents SDK, it provides a comprehensive toolkit for building capable educational agents.

The Claude Agent SDK integration enables advanced capabilities like structured planning, where agents can break down complex tasks into subtasks. Reflection capabilities allow agents to evaluate their own outputs and improve responses. Adaptive learning enables agents to adjust their behavior based on user feedback and interaction patterns.

### Layer 6: Runtime Skills plus MCP

Runtime Skills plus MCP provides domain knowledge and tool access throughout all phases. This layer is the heart of the agent's educational capabilities, containing the SKILL.md files that define procedural knowledge for educational tasks, and MCP (Model Context Protocol) servers that expose backend capabilities to the agent.

Skills in this layer include concept explanation for breaking down complex topics, quiz management for administering assessments, Socratic tutoring for guiding learning through questions, and progress motivation for celebrating achievements. The MCP server exposes backend services including content retrieval, quiz grading, progress tracking, and search functionality.

### Layer 7: A2A Protocol

A2A Protocol enables multi-FTE collaboration, introduced in Phase 2 and required in Phase 3. This protocol allows different specialized agents to communicate and coordinate, enabling scenarios where multiple digital FTEs work together on complex educational tasks that require diverse expertise.

The A2A protocol defines standard communication patterns for agent-to-agent interaction. Task delegation enables one agent to request assistance from another. Context sharing allows agents to exchange relevant information about user needs. Result coordination ensures that multiple agents working on the same task produce coherent outputs.

---

## Dual-Frontend Design

The Course Companion FTE implements a dual-frontend architecture that maximizes user reach by providing both a ChatGPT App interface and a standalone Web App. While both frontends share backend features, they maintain separate codebases optimized for their respective platforms.

### ChatGPT App Frontend

The ChatGPT App frontend is designed for Phases 1 and 2, providing immediate accessibility to over 800 million ChatGPT users. The frontend uses the OpenAI Apps SDK to create a conversational interface that leverages the chat capabilities of the ChatGPT platform.

The ChatGPT App provides several advantages. Zero user friction means users can access the application without installing anything. Conversational interface enables natural language interaction for learning. Platform reliability ensures availability through ChatGPT's infrastructure. Cost efficiency means the expensive LLM inference is handled by the ChatGPT runtime.

The app manifest defines the application's identity, description, and configuration. Actions define the available operations that can be invoked from within the conversation. The instruction set provides system prompts that guide the agent's behavior and ensure consistent educational delivery.

### Web App Frontend

The Web App frontend is required for Phase 3, providing a full-featured learning management experience. The frontend is built with Next.js and React, delivering a responsive web application that works across all devices.

The Web App provides several advantages. Full dashboard capabilities enable comprehensive progress tracking and analytics. Responsive design ensures optimal experience on desktop, tablet, and mobile devices. Administrative features enable course management and user administration. Branding customization allows for a fully branded experience.

The web application architecture follows the Next.js App Router pattern, with route groups for authentication and dashboard sections. Components are organized by feature with shared utilities for common functionality. State management uses Zustand for client-side state with React Query for server state synchronization.

---

## Zero-Backend-LLM Philosophy

The Zero-Backend-LLM architecture is a fundamental design principle for Phase 1, ensuring cost efficiency and scalability. In this architecture, all LLM inference happens in the ChatGPT frontend, while the backend handles only deterministic operations.

### Core Principle

The core principle is simple yet powerful: the backend should never perform LLM inference. Instead, it should focus on operations that can be performed deterministically without the variability and cost of language model processing. This approach results in near-zero marginal cost per user, as the expensive inference is performed by the ChatGPT runtime which users access through their existing subscriptions.

The philosophy embraces the reality that modern LLMs like Claude are already highly capable of educational tasks when provided with appropriate context and guidance. Rather than building complex RAG pipelines or fine-tuning models, the system leverages the existing capabilities of the ChatGPT platform and focuses backend resources on reliable data management.

### Backend Responsibilities

The backend in Phase 1 handles several categories of deterministic operations. Content serving involves retrieving course material from Cloudflare R2 and returning it verbatim. Progress tracking involves storing and retrieving completion data, streaks, and statistics. Quiz grading involves mechanical evaluation of answers against predefined answer keys. Access control involves checking subscription status and enforcing content restrictions. Search involves keyword or embedding-based content retrieval without semantic understanding.

Each of these operations can be implemented with standard database queries and business logic, without any need for LLM inference. The backend becomes a thin layer that connects the conversational interface to persistent storage, ensuring data consistency and reliability.

### ChatGPT Frontend Responsibilities

The ChatGPT frontend in Phase 1 handles all intelligent operations. Concept explanation involves breaking down topics at the learner's level with appropriate analogies. Question answering involves responding to user queries using course content as context. Tutoring involves guiding learning through questions and feedback. Adaptation involves adjusting tone, complexity, and approach based on learner needs. Motivation involves encouraging learners and celebrating achievements.

This separation of concerns ensures that the system remains cost-efficient while delivering high-quality educational experiences. The ChatGPT platform handles the complexity of natural language understanding and generation, while the backend provides reliable data management.

---

## Data Flow Architecture

The data flow through the system follows consistent patterns that ensure reliability and performance across all phases and frontend types.

### Phase 1 Data Flow

In Phase 1, user requests enter through the ChatGPT App interface. The ChatGPT frontend performs all intelligent work including explanation, tutoring, and adaptation. For data operations, the frontend invokes backend APIs through the MCP server. The backend APIs handle deterministic operations like content retrieval, progress tracking, quiz grading, and access control. Results return to the frontend for presentation to the user.

This data flow ensures that no LLM inference occurs on the backend, maintaining the Zero-Backend-LLM principle. The flow is efficient and scalable, with minimal server-side processing.

### Phase 2 Data Flow

In Phase 2, the data flow extends to include hybrid features. User requests for premium features enter through the frontend. The frontend invokes hybrid API endpoints that may include LLM API calls. The backend performs necessary operations including database lookups, business logic execution, and LLM API calls for the specific premium feature. Results return to the frontend for presentation. All hybrid API routes are gated behind premium subscription checks and monitored for cost.

The Phase 2 data flow maintains clear separation between deterministic and hybrid operations. Premium features are clearly identified, user-initiated, and cost-tracked.

### Phase 3 Data Flow

In Phase 3, the web application introduces additional data flow patterns. User requests from the web frontend go directly to backend APIs. The FastAPI backend orchestrates responses from content storage, databases, and LLM services as needed. The web frontend handles all presentation and state management. The ChatGPT App continues to operate with MCP server integration.

The Phase 3 data flow supports a unified backend while maintaining frontend-specific optimizations. Both frontends access the same underlying services, ensuring consistency.

---

## Technology Stack

The Course Companion FTE uses a carefully selected technology stack optimized for educational applications.

### Backend Technologies

The backend is built with FastAPI, a modern Python web framework that provides high performance, automatic OpenAPI documentation, and native type validation. Key dependencies include Pydantic for data validation, SQLAlchemy for ORM capabilities, asyncpg for async PostgreSQL connections, and aiobotocore for Cloudflare R2 access. The backend uses JWT for authentication with secure password hashing.

### Frontend Technologies

The web frontend is built with Next.js 14 using the App Router pattern. Key dependencies include React for UI components, Tailwind CSS for styling, Shadcn/UI for accessible components, Zustand for state management, and React Query for server state management. The frontend supports both light and dark modes with a custom theme configuration.

### Database Technologies

The primary database is PostgreSQL, hosted on Neon or Supabase for managed service. The database schema uses foreign key relationships for data integrity with appropriate indexes for query performance. Optional vector storage using pgvector enables semantic search capabilities.

### Storage Technologies

Content storage uses Cloudflare R2, which provides S3-compatible API access with zero egress fees. The storage organization follows a structured hierarchy separating course content, quiz files, and media assets. CDN caching through Cloudflare ensures fast content delivery globally.

### Agent Technologies

Agent capabilities are provided through the OpenAI Apps SDK for ChatGPT App integration and the Claude Agent SDK for advanced agentic behaviors. Agent skills follow the Anthropics SKILL.md pattern for consistent documentation and behavior specification.

---

## Security Considerations

The architecture includes multiple layers of security to protect user data and system integrity.

### Authentication and Authorization

User authentication uses JWT tokens with secure HTTP-only cookies. Password hashing uses bcrypt with appropriate work factors. OAuth integration supports GitHub and Google providers. Session management includes token refresh and revocation capabilities.

### Data Protection

Data at rest is encrypted using PostgreSQL's built-in encryption. Sensitive configuration uses environment variables with secret management. API communications use TLS encryption for all connections. User data is isolated by tenant where applicable.

### Access Control

Role-based access control distinguishes between student, instructor, and administrator roles. Content access is controlled by subscription tier with freemium gating. API rate limiting prevents abuse and ensures fair resource allocation. Audit logging tracks all significant operations for accountability.

### Infrastructure Security

The agent sandbox using gVisor provides process isolation. Network policies restrict communication between services. Secrets management through Dapr ensures secure credential handling. Regular security updates patch known vulnerabilities.

---

## Architecture Diagram

```mermaid
graph TD
    User[Student]
    
    subgraph "ChatGPT App Frontend"
        ChatGPT[ChatGPT Interface]
        Skills[Agent Skills]
        Instructions[System Instructions]
    end
    
    subgraph "Web App Frontend"
        NextJS[Next.js App]
        Components[React Components]
        State[State Management]
    end
    
    subgraph "MCP Server"
        MCPServer[MCP Server]
        Tools[Tool Definitions]
    end
    
    subgraph "Backend Services"
        ContentAPI[Content APIs]
        QuizAPI[Quiz APIs]
        ProgressAPI[Progress APIs]
        SearchAPI[Search APIs]
        AccessAPI[Access Control APIs]
    end
    
    subgraph "Data Layer"
        R2[Cloudflare R2]
        PostgreSQL[PostgreSQL]
        VectorDB[Vector Database]
    end
    
    subgraph "Context7 Integration"
        Ingest[Content Ingestion]
        Search[RAG Search]
    end
    
    User --> ChatGPT
    User --> NextJS
    
    ChatGPT --> Skills
    Skills --> MCPServer
    MCPServer --> ContentAPI
    MCPServer --> QuizAPI
    MCPServer --> ProgressAPI
    
    NextJS --> ContentAPI
    NextJS --> QuizAPI
    NextJS --> ProgressAPI
    
    ContentAPI --> R2
    ProgressAPI --> PostgreSQL
    SearchAPI --> VectorDB
    
    R2 --> Ingest
    VectorDB --> Search
    
    Ingest --> Context7[Context7 Service]
    Search --> Context7
```

This architecture diagram illustrates the complete data flow from users through frontends, MCP server, backend services, and data layer, with Context7 integration for intelligent content retrieval.
