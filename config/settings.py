import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv(override=True)

JIRA_URL = os.getenv("JIRA_URL", "https://your-domain.atlassian.net")
JIRA_EMAIL = os.getenv("JIRA_EMAIL", "")
JIRA_API_TOKEN = os.getenv("JIRA_API_TOKEN", "")
JIRA_PROJECT_KEY = os.getenv("JIRA_PROJECT_KEY", "PROJ")

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")

# Mock mode flag, defaults to True if missing critical variables
MOCK_MODE = os.getenv("MOCK_MODE", "false").lower() == "true" or \
            not JIRA_EMAIL or not JIRA_API_TOKEN or not GEMINI_API_KEY
