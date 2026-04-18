# System Architecture & Flow

This document provides visual flowcharts to help understand the core operational pipelines of the AI-powered Jira Automation Assistant.

## High-Level Architecture

The following diagram illustrates how the components of the platform interact with Atlassian and Google's external APIs.

```mermaid
graph TD
    User([User]) --> UI[Streamlit Frontend app.py]
    
    subgraph Core Components
        UI --> AI[AI Agent src/ai_agent.py]
        UI --> JC[Jira Client src/jira_client.py]
        UI --> CC[Confluence Client src/confluence_client.py]
    end
    
    subgraph External APIs
        AI <-->|JSON Structured Prompts| Gemini(Google Gemini API)
        JC <-->|Issue Creation| Jira(Jira REST API)
        CC <-->|Storage HTML| Conf(Confluence REST API)
    end
```

---

## 1. Ticket Generation Flow

This flowchart represents the user journey when converting natural language into a Jira ticket.

```mermaid
sequenceDiagram
    participant User
    participant Streamlit as Streamlit UI
    participant AI as AI Agent
    participant Gemini as Gemini API
    participant Jira as Jira API

    User->>Streamlit: Enters plain text issue description
    Streamlit->>AI: generate_ticket_details(user_input)
    
    alt is Mock Mode?
        AI-->>Streamlit: Return dummy JSON structure
    else Real Mode
        AI->>Gemini: Prompt with system instructions & input
        Gemini-->>AI: Return structured JSON
        AI-->>Streamlit: Return parsed ticket dictionary
    end
    
    Streamlit->>Streamlit: User reviews and edits fields visually
    
    User->>Streamlit: Clicks "Create Issue in Jira"
    Streamlit->>Jira: get_valid_issue_types()
    Jira-->>Streamlit: Return valid project types (Bug, Task, etc.)
    Streamlit->>Jira: POST /rest/api/2/issue
    
    alt is Mock Mode?
        Jira-->>Streamlit: Return Success (Mock Ticket URL)
    else Real Mode
        Jira-->>Streamlit: Return 201 Created (Ticket URL)
    end
    
    Streamlit->>User: Display Success logic & Ticket Link!
```

---

## 2. Confluence Summarization Flow

This flowchart breaks down how raw documentation is requested and then instantly summarized by the AI.

```mermaid
graph TD
    A([User Provides Page ID/URL]) --> B{Streamlit}
    B -->|Fetch URL Metadata| C[Confluence Client]
    
    C -->|GET /wiki/api/v2/pages| D[(Confluence Storage HTML)]
    D -->|Raw HTML Payload| C
    C -->|Extract Body| E[AI Agent]
    E -->|Summarization Prompt| F(Google Gemini API)
    F -->|Bullet Point Data| E
    E -->|Final Summary| B
    B -->|Render in Dashboard| G([User reads short summary])
```

> [!NOTE]
> Throughout these flows, `.env` acts as the persistent credential layer across all interactions securely. No secrets are exposed directly strictly outside the local instance.
