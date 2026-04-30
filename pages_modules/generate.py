import streamlit as st
import time
from utils.ai_generator import extract_text, generate_questions
from utils.database import save_session

def show():
    st.markdown('<div class="page-title">Generate Study Questions</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-sub">Upload your course materials to instantly generate adaptive study questions.</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns([2, 1], gap="large")
    
    with col1:
        st.markdown('<div class="section-label">Source Material</div>', unsafe_allow_html=True)
        tab_upload, tab_paste = st.tabs(["📁 Upload File", "✍️ Paste Text"])
        
        with tab_upload:
            uploaded_file = st.file_uploader("Upload PDF or Text File", type=["pdf", "txt"], label_visibility="collapsed")
        
        with tab_paste:
            pasted_text = st.text_area("Paste your study material here...", height=200, label_visibility="collapsed", placeholder="Paste your notes, articles, or book excerpts here...")
        
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown('<div class="section-label">Topic / Subject</div>', unsafe_allow_html=True)
        topic_name = st.text_input("Name this study session", placeholder="e.g. Chapter 4: Cellular Respiration", label_visibility="collapsed")
        
    with col2:
        st.markdown('<div class="section-label">Settings</div>', unsafe_allow_html=True)
        
        num_questions = st.slider("Number of Questions per Level", min_value=1, max_value=20, value=5)
        
        time_limit = st.slider("Session Time Limit (minutes)", min_value=5, max_value=120, value=30, step=5)
        
        q_types = st.multiselect(
            "Question Types", 
            ["mcq", "true_false", "short_answer", "fill_in_the_blanks"],
            default=["mcq", "true_false"]
        )
        
    st.markdown("<hr>", unsafe_allow_html=True)
    
    if st.button("🚀 Start Adaptive Mastery Path", width="stretch"):
        api_key = st.session_state.get("api_key")
        api_provider = st.session_state.get("api_provider", "Google Gemini")
        
        if not api_key:
            st.error(f"Please enter your {api_provider} API key in the sidebar.")
            return
            
        if not topic_name:
            st.error("Please enter a topic name.")
            return
            
        if not q_types:
            st.error("Please select at least one question type.")
            return
            
        with st.spinner("Analyzing material and generating Easy level questions..."):
            try:
                # 1. Extract or Get text
                text = ""
                if uploaded_file:
                    text = extract_text(uploaded_file, uploaded_file.name)
                elif pasted_text:
                    text = pasted_text
                
                if not text or not text.strip():
                    st.error("Please provide source material (upload a file or paste text).")
                    return
                
                # 2. Generate questions - Start with EASY
                questions = generate_questions(
                    text=text,
                    num_qs=num_questions,
                    difficulty="Easy",
                    q_types=q_types,
                    provider=api_provider,
                    api_key=api_key
                )
                
                # 3. Initialize Adaptive Session State
                st.session_state["current_practice_questions"] = questions
                st.session_state["current_topic"] = topic_name
                st.session_state["current_level"] = "Easy"
                st.session_state["time_limit"] = time_limit
                st.session_state["start_time"] = time.time()
                st.session_state["source_text"] = text # Keep for next levels
                st.session_state["q_types"] = q_types
                st.session_state["num_qs"] = num_questions
                st.session_state["attempts"] = 0
                
                st.success(f"Starting Level: EASY")
                time.sleep(1)
                
                # Redirect to practice page
                st.session_state["page"] = "practice"
                st.rerun()
                
            except Exception as e:
                st.error(f"An error occurred during generation: {str(e)}")
