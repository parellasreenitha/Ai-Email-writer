import os
import streamlit as st
import streamlit.components.v1 as components
from dotenv import load_dotenv
from google import genai
from google.genai import types

# Load environment variables
load_dotenv()

# Streamlit Page Configuration
st.set_page_config(page_title="AI Email Writer", page_icon="✉️", layout="centered")

# --- CUSTOM CSS INJECTION ---
# Custom styles for backgrounds, custom borders, and styling the preview box
st.markdown("""
    <style>
    .stTextArea textarea {
        border-radius: 10px;
        border: 2px solid #4A90E2 !important;
    }
    .preview-box {
        background-color: #f4f6f9;
        padding: 20px;
        border-radius: 8px;
        border-left: 5px solid #4A90E2;
        margin-top: 10px;
    }
    h1 {
        color: #4A90E2;
    }
    </style>
    """, unsafe_allow_html=True)

st.title("✉️ AI Email Writer")
st.write("Generate professional, beautifully formatted markdown emails instantly.")

# Ensure API key is configured
if not os.getenv("GEMINI_API_KEY"):
    st.error("Missing API Key! Please configure `GEMINI_API_KEY` in your `.env` file.")
    st.stop()

# Initialize the Gemini Client
@st.cache_resource
def get_gemini_client():
    return genai.Client()

client = get_gemini_client()

# Web Form Input
user_prompt = st.text_area(
    "What should this email be about?", 
    placeholder="e.g., A formal follow-up email to a hiring manager after an interview last Tuesday..."
)

# A session state placeholder to safely trigger custom JS executions
if "js_trigger" not in st.session_state:
    st.session_state.js_trigger = False

if st.button("Generate Email", type="primary"):
    if not user_prompt.strip():
        st.warning("Please enter a prompt first.")
    else:
        with st.spinner("Writing your email..."):
            try:
                # Configure the AI behavior
                config = types.GenerateContentConfig(
                    system_instruction=(
                        "You are an expert email writer. Write a well-structured email based on the user's request. "
                        "Format your entire response as a clean Markdown document using proper headers (#), "
                        "bullet points, and bold text where appropriate."
                    )
                )

                # Call the model
                response = client.models.generate_content(
                    model='gemini-2.5-flash',
                    contents=user_prompt,
                    config=config
                )
                
                st.session_state.email_content = response.text
                st.session_state.js_trigger = True
                st.success("Generation Complete!")

            except Exception as e:
                st.error(f"An error occurred: {e}")

# Render response if it exists in session state
if "email_content" in st.session_state:
    st.markdown("### Preview:")
    
    # Using the injected CSS class inside a styled container block
    st.markdown(f'<div class="preview-box">', unsafe_allow_html=True)
    st.markdown(st.session_state.email_content)
    st.markdown('</div>', unsafe_allow_html=True)
    
    st.divider()

    # Provide a quick button to download the markdown file directly from the browser
    st.download_button(
        label="📥 Download Markdown File",
        data=st.session_state.email_content,
        file_name="generated_email.md",
        mime="text/markdown"
    )

# --- JAVASCRIPT INJECTION ---
# Triggers a browser alert notification window when content has finished loading
if st.session_state.js_trigger:
    components.html(
        """
        <script>
            alert("Your professional email has been generated successfully!");
        </script>
        """,
        height=0,
        width=0,
    )
    # Reset trigger to prevent the popup repeating on page refreshes
    st.session_state.js_trigger = False