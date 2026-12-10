import os
import streamlit as st
from dotenv import load_dotenv
from google import genai
from google.genai import types

# 1. Load environment variables from .env
load_dotenv()
API_KEY = os.getenv("GEMINI_API_KEY")

# 2. Page Configuration
st.set_page_config(
    page_title="AI Email Writer",
    page_icon="✉️",
    layout="wide"
)

# Custom CSS for cleaner spacing
st.markdown("""
    <style>
    .main-header {font-size: 2.2rem; font-weight: 700; margin-bottom: 0.2rem;}
    .sub-header {color: #666; margin-bottom: 1.5rem;}
    </style>
""", unsafe_allow_html=True)

# 3. Initialize Gemini Client
@st.cache_resource
def get_client(api_key):
    return genai.Client(api_key=api_key)

# 4. Sidebar Settings
with st.sidebar:
    st.header("⚙️ Email Settings")
    
    # Allow fallback API key input in UI if .env isn't set
    if not API_KEY:
        API_KEY = st.text_input("Enter Gemini API Key", type="password")
        st.caption("Tip: Add GEMINI_API_KEY to your .env file to skip this.")

    model_choice = st.selectbox(
        "Model",
        options=["gemini-3.5-flash-lite"],
        index=0,
        help="Flash is faster; Pro is better for complex or sensitive emails."
    )
    
    tone = st.selectbox(
        "Tone",
        ["Professional", "Friendly & Warm", "Direct & Concise", "Persuasive", "Apologetic", "Formal"]
    )
    
    length = st.select_slider(
        "Email Length",
        options=["Short", "Medium", "Detailed"],
        value="Medium"
    )
    
    include_subject = st.checkbox("Generate Subject Line", value=True)
    st.divider()
    st.caption("Built with Streamlit & Google GenAI SDK")

# 5. Main UI Layout
st.markdown('<div class="main-header">✉️ AI Email Generator</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">Turn a quick prompt into a polished, ready-to-send email.</div>', unsafe_allow_html=True)

col1, col2 = st.columns([1, 1.2], gap="large")

with col1:
    st.subheader("1. Email Details")
    
    with st.form("email_form"):
        sender_name = st.text_input("Your Name (Optional)", placeholder="e.g., Rahul Sharma")
        recipient = st.text_input("Recipient / Role (Optional)", placeholder="e.g., Hiring Manager, Team Lead, Client")
        
        topic = st.text_area(
            "What is this email about? *",
            placeholder="e.g., Requesting 2 days of sick leave starting today due to fever. My colleague Priya will cover urgent tasks.",
            height=150
        )
        
        extra_context = st.text_input(
            "Key points or constraints (Optional)",
            placeholder="e.g., Mention deadline is Friday, ask for a 15-min call"
        )
        
        submitted = st.form_submit_button("✨ Generate Email", use_container_width=True, type="primary")

with col2:
    st.subheader("2. Generated Draft")
    
    if submitted:
        if not API_KEY:
            st.error("Please provide your Gemini API Key in the `.env` file or the sidebar.")
        elif not topic.strip():
            st.warning("Please enter what the email is about before generating.")
        else:
            with st.spinner("Drafting your email..."):
                try:
                    client = get_client(API_KEY)
                    
                    # Build structured prompt
                    prompt_parts = [
                        f"Write a {tone.lower()} email.",
                        f"Length preference: {length}.",
                        f"Topic/Purpose: {topic}"
                    ]
                    if recipient:
                        prompt_parts.append(f"Recipient: {recipient}")
                    if sender_name:
                        prompt_parts.append(f"Sender Name: {sender_name}")
                    if extra_context:
                        prompt_parts.append(f"Additional details to include: {extra_context}")
                    if include_subject:
                        prompt_parts.append("Include a clear, relevant Subject line at the top.")
                    else:
                        prompt_parts.append("Do not include a subject line, only the email body.")
                    
                    prompt_parts.append("Output ONLY the ready-to-send email without conversational filler before or after.")
                    full_prompt = "\n".join(prompt_parts)

                    response = client.models.generate_content(
                        model=model_choice,
                        contents=full_prompt,
                        config=types.GenerateContentConfig(
                            temperature=0.7,
                        )
                    )
                    
                    st.session_state["generated_email"] = response.text
                except Exception as e:
                    st.error(f"An error occurred: {e}")

    # Display output if available
    if "generated_email" in st.session_state:
        email_text = st.session_state["generated_email"]
        
        # Editable text area so user can tweak before copying
        edited_email = st.text_area(
            "Review & Edit:",
            value=email_text,
            height=300
        )
        
        # Easy copy block (Streamlit code blocks have a built-in copy icon in the top-right)
        st.caption("Click the copy icon in the top-right corner of the box below to copy:")
        st.code(edited_email, language=None)
        
        # Download button
        st.download_button(
            label="📥 Download as .txt",
            data=edited_email,
            file_name="email_draft.txt",
            mime="text/plain"
        )
    else:
        st.info("Fill out the details on the left and click **Generate Email** to see your draft here.")