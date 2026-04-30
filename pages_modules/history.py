import streamlit as st
from utils.database import get_all_sessions, get_session_questions

def show():
    st.markdown('<div class="page-title">Session History</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-sub">Review your past performance and specific question attempts.</div>', unsafe_allow_html=True)
    
    sessions = get_all_sessions()
    
    if not sessions:
        st.info("No history yet. Complete a practice session to see it here!")
        return

    # Display sessions in a clean list
    for s in sessions:
        with st.expander(f"📅 {s['date']} — {s['topic']} — Score: {s['score_pct']}%"):
            st.write(f"**Total Questions:** {s['total']}")
            st.write(f"**Correct Answers:** {s['correct']}")
            
            if st.button(f"View Detailed Results", key=f"view_{s['id']}"):
                questions = get_session_questions(s["id"])
                st.markdown("<hr>", unsafe_allow_html=True)
                for i, q in enumerate(questions):
                    st.markdown(f'<div class="q-number">QUESTION {i+1}</div>', unsafe_allow_html=True)
                    st.write(f"**Q:** {q['question']}")
                    st.write(f"**Your Answer:** {q['user_answer']}")
                    st.write(f"**Correct Answer:** {q['answer']}")
                    
                    status_color = "#1D9E75" if q["is_correct"] else "#FF6B6B"
                    status_text = "Correct" if q["is_correct"] else "Incorrect"
                    st.markdown(f'<span style="color:{status_color}; font-weight:bold;">{status_text}</span>', unsafe_allow_html=True)
                    
                    if not q["is_correct"]:
                        if f"hist_ai_cache_{q['id']}" not in st.session_state:
                            if st.button(f"🧠 AI Analyze This Mistake", key=f"btn_hist_ai_{q['id']}"):
                                with st.spinner("AI is analyzing..."):
                                    try:
                                        from utils.ai_generator import analyze_mistake
                                        analysis = analyze_mistake(
                                            question=q["question"],
                                            correct_answer=q["answer"],
                                            user_answer=q["user_answer"],
                                            topic=s["topic"],
                                            provider=st.session_state.get("api_provider"),
                                            api_key=st.session_state.get("api_key")
                                        )
                                        st.session_state[f"hist_ai_cache_{q['id']}"] = analysis
                                        st.rerun()
                                    except Exception as e:
                                        st.error(f"Error: {e}")
                        
                        if f"hist_ai_cache_{q['id']}" in st.session_state:
                            st.markdown(f'<div class="exp-box"><strong>🧠 AI Master Analysis:</strong><br><br>{st.session_state[f"hist_ai_cache_{q["id"]}"]}</div>', unsafe_allow_html=True)

                    st.markdown("<br>", unsafe_allow_html=True)
                    
            if st.button(f"Practice Again", key=f"redo_{s['id']}"):
                # Load questions back into session state
                db_qs = get_session_questions(s["id"])
                # Map back to the format practice.py expects
                st.session_state["current_practice_questions"] = [
                    {
                        "id": q["id"],
                        "question": q["question"],
                        "type": q["q_type"],
                        "difficulty": q["difficulty"],
                        "answer": q["answer"],
                        "explanation": "" # Explanation might not be in the questions table if not saved
                    } for q in db_qs
                ]
                st.session_state["current_topic"] = s["topic"]
                st.session_state["page"] = "practice"
                st.rerun()
