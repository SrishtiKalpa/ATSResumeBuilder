import streamlit as st
from src.ui.main_ui import main_ui
from src.utils.ollama_utils import check_ollama_connection

def main():
    # Set page configuration
    st.set_page_config(
        page_title="ResumeCraft AI",
        page_icon="📄",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # Check Ollama connection
    is_connected, connection_msg = check_ollama_connection()
    if not is_connected:
        st.error(f"❌ {connection_msg}")
        return
    
    # Display the main UI
    main_ui()

if __name__ == "__main__":
    main()
