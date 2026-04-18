import requests
import json
import logging
from requests.auth import HTTPBasicAuth

from config.settings import JIRA_URL, JIRA_EMAIL, JIRA_API_TOKEN, JIRA_PROJECT_KEY, MOCK_MODE

logger = logging.getLogger(__name__)

def get_valid_issue_types(mock_mode: bool = False) -> list:
    """
    Fetches the valid issue types directly from this Jira project to prevent 400 validation errors.
    """
    if mock_mode or MOCK_MODE or not all([JIRA_URL, JIRA_EMAIL, JIRA_API_TOKEN]):
        return ["Bug", "Task", "Story", "Epic"]
    
    url = f"{JIRA_URL}/rest/api/2/project/{JIRA_PROJECT_KEY}"
    auth = HTTPBasicAuth(JIRA_EMAIL, JIRA_API_TOKEN)
    headers = {"Accept": "application/json"}
    
    try:
        response = requests.get(url, headers=headers, auth=auth, timeout=5)
        if response.status_code == 200:
            data = response.json()
            types = [it["name"] for it in data.get("issueTypes", []) if not it.get("subtask", False)]
            return types if types else ["Bug", "Task", "Story", "Epic"]
    except Exception as e:
        logger.error(f"Failed to fetch issue types: {e}")
        
    return ["Bug", "Task", "Story", "Epic"]


def create_jira_issue(summary: str, description: str, priority: str, issue_type: str, mock_mode: bool = False) -> dict:
    """
    Creates a Jira issue via the Jira REST API.
    If mock_mode is True, simulates a successful API response.
    """
    if mock_mode or MOCK_MODE:
        logger.info("MOCK MODE ENABLED: Skipping actual Jira API call.")
        return {
            "success": True,
            "key": f"{JIRA_PROJECT_KEY}-MOCK123",
            "url": f"{JIRA_URL}/browse/{JIRA_PROJECT_KEY}-MOCK123",
            "message": "Mock ticket created successfully!"
        }

    if not all([JIRA_URL, JIRA_EMAIL, JIRA_API_TOKEN]):
        return {
            "success": False,
            "message": "Missing Jira credentials. Check .env configuration."
        }

    url = f"{JIRA_URL}/rest/api/3/issue"
    auth = HTTPBasicAuth(JIRA_EMAIL, JIRA_API_TOKEN)
    headers = {
        "Accept": "application/json",
        "Content-Type": "application/json"
    }

    # Map priority to standard Jira priorities
    # In Jira, priorities usually require IDs, but standard names can work depending on configuration.
    # To be safer and more generic, we only send standard mappings or omit it if not known.
    # Note: For Jira Data Center vs Cloud, API v3 usually requires an Atlassian Document Format (ADF) description
    # or just a text string in v2. We'll use v2 for simpler JSON payload.
    # Wait, the URL above is v3. Let's switch to v2 for simple string description.
    url = f"{JIRA_URL}/rest/api/2/issue"

    payload = {
        "fields": {
            "project": {
                "key": JIRA_PROJECT_KEY
            },
            "summary": summary,
            "description": description,
            "issuetype": {
                "name": issue_type
            }
        }
    }
    
    # Not all projects have the same priority names, but we try common ones.
    # It is often safer to omit priority if it causes a 400 Bad Request on custom setups, 
    # but we'll include it per requirements.
    if priority:
        payload["fields"]["priority"] = {"name": priority}

    try:
        response = requests.post(url, data=json.dumps(payload), headers=headers, auth=auth)
        if response.status_code == 201:
            data = response.json()
            return {
                "success": True,
                "key": data["key"],
                "url": f"{JIRA_URL}/browse/{data['key']}",
                "message": f"Successfully created {data['key']}."
            }
        else:
            logger.error(f"Failed to create Jira issue: {response.text}")
            return {
                "success": False,
                "message": f"Jira API Error ({response.status_code}): {response.text}"
            }
    except Exception as e:
        logger.error(f"Request exception: {e}")
        return {
            "success": False,
            "message": str(e)
        }
