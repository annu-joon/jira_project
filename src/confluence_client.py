import requests
import logging
from requests.auth import HTTPBasicAuth

from config.settings import JIRA_URL, JIRA_EMAIL, JIRA_API_TOKEN, MOCK_MODE

logger = logging.getLogger(__name__)

def get_confluence_page_content(page_id: str, mock_mode: bool = False) -> dict:
    """
    Fetches the content of a Confluence page via its Page ID.
    """
    if mock_mode or MOCK_MODE:
        logger.info("MOCK MODE ENABLED: Skipping actual Confluence API call.")
        return {
            "success": True,
            "title": "Mock Confluence Documentation",
            "content": "<h1>Mock Document</h1><p>This is a simulated response capturing the essence of the login flow architecture.</p>"
        }

    if not all([JIRA_URL, JIRA_EMAIL, JIRA_API_TOKEN]):
        return {
            "success": False,
            "message": "Missing credentials. Check .env configuration."
        }

    # Extract page ID if the user provides a full URL
    if "pages/" in page_id:
        try:
            page_id = page_id.split("pages/")[1].split("/")[0]
        except IndexError:
            pass

    # The typical Confluence Cloud API path
    base_url = JIRA_URL.rstrip("/")
    if base_url.endswith("/jira"):
        base_url = base_url.replace("/jira", "")

    url = f"{base_url}/wiki/api/v2/pages/{page_id}?body-format=storage"
    
    auth = HTTPBasicAuth(JIRA_EMAIL, JIRA_API_TOKEN)
    headers = {
        "Accept": "application/json"
    }

    try:
        response = requests.get(url, headers=headers, auth=auth)
        if response.status_code == 200:
            data = response.json()
            title = data.get("title", "Untitled")
            body = data.get("body", {}).get("storage", {}).get("value", "")
            return {
                "success": True,
                "title": title,
                "content": body
            }
        else:
            logger.error(f"Failed to fetch Confluence page: {response.text}")
            return {
                "success": False,
                "message": f"API Error ({response.status_code}): {response.text}"
            }
    except Exception as e:
        logger.error(f"Request exception: {e}")
        return {
            "success": False,
            "message": str(e)
        }
