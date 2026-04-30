import streamlit as st
import random
import time
from utils.database import get_due_reviews, remove_review, get_all_reviews

# Import ai analysis function
from utils.ai_generator import analyze_mistake

def show():
    st.markdown('<div class="page-title">AI Coaching & Review</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-sub">Understand your mistakes with AI analysis and get back on the path to mastery.</div>', unsafe_allow_html=True)
    
    due_questions = get_due_reviews()
    all_reviews = get_all_reviews()
    
    # Check if we are in "Immediate Coaching" mode from Practice
    is_immediate = st.session_state.get("review_mode") == "immediate"
    
    # If nothing is due, but we have total questions, and user wants to see them or was just sent here
    if not due_questions and not is_immediate:
        if all_reviews:
            st.success("🎉 No questions are due for review today, but let's keep practicing!")
            st.info(f"You have **{len(all_reviews)}** total questions in your review queue.")
            if st.button("🚀 Start Coaching Session Now"):
                st.session_state["review_mode"] = "all"
                st.rerun()
        else:
            st.info("Questions you miss during practice will appear here for review and coaching.")
        
        # ── Review Queue Dashboard (Always show when empty) ──────────────────
        st.markdown("<br><hr>", unsafe_allow_html=True)
        with st.expander("📋 View Your Entire Review Queue"):
            if all_reviews:
                st.markdown(f'<div class="section-label">{len(all_reviews)} Questions Total</div>', unsafe_allow_html=True)
                for rq in all_reviews:
                    st.markdown(f"""
                    <div style="background:#FFFFFF; padding:20px; border-radius:18px; border:2px solid #1A202C; margin-bottom:15px; box-shadow: 4px 4px 0px #1A202C;">
                        <div style="display:flex; justify-content:space-between; margin-bottom:12px;">
                            <span class="badge badge-short">{rq['topic']}</span>
                            <span style="font-size:12px; color:#4A5568; font-weight:700;">Next Review: {rq['next_review']}</span>
                        </div>
                        <div style="font-size:16px; color:#1A202C; font-weight:500;">{rq['question']}</div>
                    </div>
                    """, unsafe_allow_html=True)
            else:
                st.info("Your review queue is empty. Keep practicing!")
        return

    # Determine which questions to show
    if is_immediate or st.session_state.get("review_mode") == "all":
        questions_to_show = all_reviews
    else:
        questions_to_show = due_questions

    if not questions_to_show:
        st.info("No questions to display. Try practicing more topics first!")
        return

    st.markdown(f'<div class="section-label">{len(questions_to_show)} Questions to Analyze</div>', unsafe_allow_html=True)
    
    if "review_index" not in st.session_state:
        st.session_state["review_index"] = 0
        
    idx = st.session_state["review_index"]
    
    if idx >= len(questions_to_show):
        st.success("Coaching session complete!")
        if st.button("Finish and Continue Learning"):
            st.session_state["review_index"] = 0
            st.session_state["review_mode"] = None
            st.session_state["ai_coaching_cache"] = {}
            st.session_state["page"] = "generate"
            st.rerun()
        return
        
    q = questions_to_show[idx]
    
    with st.container():
        st.markdown(f'<div class="q-number" style="color:#FF6B6B;">MISTAKE ANALYSIS {idx + 1}</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="q-text">{q["question"]}</div>', unsafe_allow_html=True)
        st.markdown(f'<span class="badge badge-short">{q["topic"]}</span>', unsafe_allow_html=True)
        st.markdown("<br><br>", unsafe_allow_html=True)
        
        if "show_answer" not in st.session_state:
            st.session_state["show_answer"] = False
            
        if not st.session_state["show_answer"]:
            if st.button("🔍 Analyze My Mistake", width="stretch"):
                st.session_state["show_answer"] = True
                st.rerun()
        else:
            # AI Coaching Logic
            if "ai_coaching_cache" not in st.session_state:
                st.session_state["ai_coaching_cache"] = {}
            
            q_key = f"q_{q['id']}"
            
            if q_key not in st.session_state["ai_coaching_cache"]:
                with st.spinner("AI is analyzing your reasoning..."):
                    try:
                        analysis = analyze_mistake(
                            question=q["question"],
                            correct_answer=q["answer"],
                            user_answer=q.get("last_user_answer", "Not captured"),
                            topic=q["topic"],
                            provider=st.session_state.get("api_provider"),
                            api_key=st.session_state.get("api_key")
                        )
                        st.session_state["ai_coaching_cache"][q_key] = analysis
                    except Exception as e:
                        st.session_state["ai_coaching_cache"][q_key] = f"Error: {e}"
            
            analysis_text = st.session_state["ai_coaching_cache"][q_key]
            
            # Display Flow
            if q.get("last_user_answer"):
                st.markdown(f'<div style="background:#FEE4E2; padding:20px; border-radius:18px; margin-bottom:15px; border: 2px solid #1A202C; border-left-width: 8px; border-left-color: #FF6B6B; color: #1A202C;"><strong>Your Mistake:</strong> "{q["last_user_answer"]}"</div>', unsafe_allow_html=True)
            
            st.markdown('<div class="section-label">AI Diagnostic Analysis</div>', unsafe_allow_html=True)
            st.markdown(f'<div class="exp-box"><strong>🧠 Reasoning Gap Analysis:</strong><br><br>{analysis_text}</div>', unsafe_allow_html=True)
            
            st.markdown(f'<div class="exp-box"><strong>✅ The Master Correct Answer:</strong> {q["answer"]}</div>', unsafe_allow_html=True)
            
            # Strong Complements
            complements = [
                "You're a brilliant learner! This mistake is just your brain making a more complex connection. 🌟",
                "I'm so proud of your resilience. Understanding this error is a MAJOR win! 🏆",
                "You've got the grit of a champion. Let's crush the next level together! 🚀",
                "Your focus is incredible. You're not just studying; you're mastering. ✨",
                "You are unstoppable! Every review session makes you sharper. 👑"
            ]
            st.markdown(f'<div style="background: rgba(29, 158, 117, 0.1); padding: 15px; border-radius: 12px; border: 1px solid #1D9E75; text-align: center; margin-top: 20px; font-weight: 600; color: #1D9E75;">🔥 {random.choice(complements)}</div>', unsafe_allow_html=True)

            st.markdown("<br>", unsafe_allow_html=True)
            st.write("Do you feel ready to try this again?")
            col1, col2 = st.columns(2)
            
            with col1:
                if st.button("✅ I Understand Now", width="stretch"):
                    remove_review(q["question"])
                    st.session_state["review_index"] += 1
                    st.session_state["show_answer"] = False
                    st.rerun()
            
            with col2:
                if st.button("🔁 Review Again Later", width="stretch"):
                    st.session_state["review_index"] += 1
                    st.session_state["show_answer"] = False
                    st.rerun()
                    
    if st.button("Exit Coaching"):
        st.session_state["review_index"] = 0
        st.session_state["show_answer"] = False
        st.session_state["review_mode"] = None
        st.session_state["ai_coaching_cache"] = {}
        st.session_state["page"] = "generate"
        st.rerun()

    # ── Review Queue Dashboard (Always show at the very bottom) ────────────
    st.markdown("<br><hr>", unsafe_allow_html=True)
    with st.expander("📋 View Your Entire Review Queue"):
        if all_reviews:
            st.markdown(f'<div class="section-label">{len(all_reviews)} Questions Total</div>', unsafe_allow_html=True)
            for rq in all_reviews:
                st.markdown(f"""
                <div style="background:#FFFFFF; padding:20px; border-radius:18px; border:2px solid #1A202C; margin-bottom:15px; box-shadow: 4px 4px 0px #1A202C;">
                    <div style="display:flex; justify-content:space-between; margin-bottom:12px;">
                        <span class="badge badge-short">{rq['topic']}</span>
                        <span style="font-size:12px; color:#4A5568; font-weight:700;">Next Review: {rq['next_review']}</span>
                    </div>
                    <div style="font-size:16px; color:#1A202C; font-weight:500;">{rq['question']}</div>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.info("Your review queue is empty. Keep practicing!")
