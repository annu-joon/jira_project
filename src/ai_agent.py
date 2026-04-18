import json
import logging
import google.generativeai as genai
from config.settings import GEMINI_API_KEY

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Configure the API key
if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)

def generate_ticket_details(user_input: str, mock_mode: bool = False) -> dict:
    """
    Takes plain English input and returns a structured Jira ticket dictionary.
    """
    if mock_mode or not GEMINI_API_KEY or GEMINI_API_KEY == "your-gemini-api-key":
        logger.warning("MOCK MODE or missing API key. Returning a fallback structured object.")
        return {
            "summary": "Mock: " + user_input[:50] + "...",
            "description": f"Generated from: {user_input}",
            "priority": "Medium",
            "issue_type": "Task"
        }

    prompt = f"""
    You are an expert agile project manager and technical lead.
    Please convert the following user input into a structured Jira ticket.
    Return ONLY a valid JSON object with the following keys:
    - "summary": A concise title for the issue.
    - "description": A detailed description, including steps to reproduce if applicable, and expected behavior.
    - "priority": Choose one of "Highest", "High", "Medium", "Low", "Lowest".
    - "issue_type": Choose one of "Bug", "Task", "Story", "Epic".

    User Input:
    {user_input}
    """

    try:
        model = genai.GenerativeModel("gemini-3.1-flash-lite-preview")
        response = model.generate_content(
            prompt,
            generation_config=genai.GenerationConfig(
                response_mime_type="application/json"
            )
        )
        
        # Ensure we parse the JSON correctly
        try:
            structured_data = json.loads(response.text)
            return structured_data
        except json.JSONDecodeError:
            # Fallback if the model didn't return strict JSON despite the config
            logger.error("Failed to parse JSON from model response.")
            return {
                "summary": "Failed to parse API response",
                "description": response.text,
                "priority": "Medium",
                "issue_type": "Task"
            }
            
    except Exception as e:
        logger.error(f"Error calling Gemini API: {e}")
        return {
            "summary": "Error generating ticket",
            "description": f"Details: {str(e)}",
            "priority": "Medium",
            "issue_type": "Task"
        }

def summarize_confluence_content(content: str, mock_mode: bool = False) -> str:
    """
    Takes raw Confluence page content (HTML or text) and returns a summary.
    """
    if mock_mode or not GEMINI_API_KEY or GEMINI_API_KEY == "your-gemini-api-key":
        logger.warning("MOCK MODE or missing API key. Returning a fallback summary.")
        return "Mock Summary: This page appears to describe an important internal system or process. Provide an API key for a real outline."

    prompt = f"""
    You are an expert technical writer.
    Please read the following Confluence page content and provide a concise, high-level summary (bullet points preferred) of its main points.
    
    Content:
    {content}
    """

    try:
        model = genai.GenerativeModel("gemini-3.1-flash-lite-preview")
        response = model.generate_content(prompt)
        return response.text
            
    except Exception as e:
        logger.error(f"Error calling Gemini API for summarization: {e}")
        return f"Error generating summary: {str(e)}"
