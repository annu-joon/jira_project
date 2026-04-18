import streamlit as st
import json

from src.ai_agent import generate_ticket_details
from src.jira_client import create_jira_issue, get_valid_issue_types
from config.settings import MOCK_MODE, JIRA_PROJECT_KEY

st.set_page_config(page_title="AI Jira Assistant", page_icon="📝", layout="centered")

st.title("🤖 AI-Powered Jira Assistant")
st.markdown("Convert your natural language problem descriptions into structured Jira tickets automatically.")

# Sidebar for configuration
st.sidebar.header("Configuration")
mock_mode_ui = st.sidebar.checkbox("Enable Mock Mode", value=MOCK_MODE, help="If enabled, it simulates the Jira API rather than actually creating an issue.")
st.sidebar.write(f"**Target Project Key:** {JIRA_PROJECT_KEY}")
st.sidebar.markdown("---")
st.sidebar.markdown("""
**Instructions:**
1. Describe your issue in the text box.
2. Click **Generate Ticket**.
3. Review the proposed fields.
4. Click **Create Issue in Jira** to submit.
""")

# Main UI Tabs
tab1, tab2 = st.tabs(["Create Jira Ticket", "Summarize Confluence"])

with tab1:
    st.subheader("1. Describe the Issue")
    user_input = st.text_area(
        "What's the problem or task?", 
        height=150,
        placeholder="e.g. The login API fails intermittently when the user enters a wrong password..."
    )

    if "generated_ticket" not in st.session_state:
        st.session_state.generated_ticket = None

    if st.button("Generate Ticket", type="primary"):
        if not user_input.strip():
            st.error("Please enter an issue description.")
        else:
            with st.spinner("Analyzing input with AI..."):
                ticket_details = generate_ticket_details(user_input, mock_mode=mock_mode_ui)
                if "summary" in ticket_details:
                    st.session_state.generated_ticket = ticket_details
                    st.success("Ticket details generated!")
                else:
                    st.error("Failed to generate ticket details. Please try again.")

    # Display Generated Ticket
    if st.session_state.generated_ticket:
        st.subheader("2. Review Ticket Details")
        
        valid_types = get_valid_issue_types(mock_mode=mock_mode_ui)
        generated_type = st.session_state.generated_ticket.get("issue_type", "Task")
        default_index = valid_types.index(generated_type) if generated_type in valid_types else 0
        
        # We display it as editable fields so the user can tweak it before submission
        with st.form("ticket_form"):
            col1, col2 = st.columns(2)
            with col1:
                issue_type = st.selectbox("Issue Type", valid_types, index=default_index)
            with col2:
                priority = st.selectbox(
                    "Priority", 
                    ["Highest", "High", "Medium", "Low", "Lowest"], 
                    index=["Highest", "High", "Medium", "Low", "Lowest"].index(st.session_state.generated_ticket.get("priority", "Medium")) if st.session_state.generated_ticket.get("priority", "Medium") in ["Highest", "High", "Medium", "Low", "Lowest"] else 2
                )
                
            summary = st.text_input("Summary", value=st.session_state.generated_ticket.get("summary", ""))
            description = st.text_area("Description", value=st.session_state.generated_ticket.get("description", ""), height=200)
            
            submit_to_jira = st.form_submit_button("Create Issue in Jira")
            
            if submit_to_jira:
                with st.spinner("Pushing to Jira..."):
                    response = create_jira_issue(
                        summary=summary,
                        description=description,
                        priority=priority,
                        issue_type=issue_type,
                        mock_mode=mock_mode_ui
                    )
                    
                    if response.get("success"):
                        st.success(response.get("message"))
                        st.markdown(f"**[View Ticket in Jira]({response.get('url')})**")
                        st.balloons()
                    else:
                        st.error(response.get("message"))

with tab2:
    st.subheader("Summarize Confluence Page")
    from src.confluence_client import get_confluence_page_content
    from src.ai_agent import summarize_confluence_content

    page_id = st.text_input("Confluence Page ID or URL", placeholder="e.g. 123456789 or https://domain.atlassian.net/wiki/spaces/SPACE/pages/123456789/Title")
    
    if st.button("Summarize Page", type="secondary"):
        if not page_id.strip():
            st.error("Please enter a page ID or URL.")
        else:
            with st.spinner("Fetching page from Confluence..."):
                confluence_res = get_confluence_page_content(page_id, mock_mode=mock_mode_ui)
            
            if confluence_res.get("success"):
                st.success(f"Fetched page: {confluence_res.get('title')}")
                with st.spinner("Generating summary with AI..."):
                    summary_text = summarize_confluence_content(confluence_res.get("content"), mock_mode=mock_mode_ui)
                st.markdown("### 📝 Summary")
                st.markdown(summary_text)
            else:
                st.error(confluence_res.get("message"))
