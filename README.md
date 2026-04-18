# AI-Powered Jira Automation Assistant

A Streamlit application that uses Google Gemini AI to convert natural language problem descriptions into structured Jira tickets, and then automatically pushes them to your Jira instance.

## Features
- **Natural Language Parsing**: Just type how you would normally explain a bug or a task. The AI structures it into Summary, Description, Priority, and Issue Type.
- **Jira Integration**: Directly creates issues in your Jira project using the Jira REST API.
- **Mock Mode**: Can be toggled to simulate Jira API responses, perfect for testing without creating dummy tickets.

## Prerequisites
- Python 3.8+
- [Free Jira Account](https://www.atlassian.com/software/jira/free)
- [Gemini API Key](https://aistudio.google.com/app/apikey)

## Setup

1. **Clone/Navigate to the project directory**
2. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```
3. **Configuration**
   Copy `.env.example` to `.env` and fill in your credentials:
   ```bash
   cp .env.example .env
   ```
   **How to get Jira API Token:**
   - Go to Atlassian Account Settings -> Security -> Create and manage API tokens.
   - Click "Create API token".
   **Project Key:**
   - E.g. If your tickets look like `PROJ-123`, the project key is `PROJ`.

## Running the App

```bash
streamlit run app.py
```

## How to use
1. Open the app in your browser (usually `http://localhost:8501`).
2. Type an issue description in the text box (you can find examples in `examples/sample_inputs.txt`).
3. Click "Generate Ticket". The AI will draft the ticket structure.
4. Review the drafted fields (Summary, Description, Priority, Issue Type). You can edit them manually if needed.
5. Click "Create Issue in Jira" to push it. (Ensure "Mock Mode" is unchecked to actually push it).
