import streamlit as st
import time
from utils.database import save_session
from utils.ai_generator import generate_questions

def show():
    st.markdown('<div class="page-title">Adaptive Mastery Path</div>', unsafe_allow_html=True)
    
    questions = st.session_state.get("current_practice_questions")
    topic = st.session_state.get("current_topic", "General Study")
    level = st.session_state.get("current_level", "Easy")
    
    if not questions:
        st.warning("No questions generated yet. Please go to the 'Generate Questions' page first.")
        if st.button("Go to Generate"):
            st.session_state["page"] = "generate"
            st.rerun()
        return

    # ── Timer & Progress Header ──────────────────────────────────────────────
    time_limit = st.session_state.get("time_limit", 30)
    start_time = st.session_state.get("start_time", time.time())
    elapsed = time.time() - start_time
    remaining = max(0, (time_limit * 60) - elapsed)
    
    t_col1, t_col2, t_col3 = st.columns([1, 2, 1])
    with t_col1:
        st.markdown(f'<div class="section-label">Level: {level.upper()}</div>', unsafe_allow_html=True)
    with t_col2:
        mins, secs = divmod(int(remaining), 60)
        color = "#FF6B6B" if remaining < 300 else "#1D9E75"
        st.markdown(f'<div style="text-align:center; font-family:Syne; font-size:20px; color:{color}; font-weight:700;">⏱️ {mins:02d}:{secs:02d} Remaining</div>', unsafe_allow_html=True)
    with t_col3:
        st.markdown(f'<div class="section-label" style="text-align:right;">Attempt: {st.session_state.get("attempts", 0) + 1}</div>', unsafe_allow_html=True)

    st.markdown(f'<div class="page-sub">Topic: {topic}</div>', unsafe_allow_html=True)
    
    if "user_answers" not in st.session_state:
        st.session_state["user_answers"] = {}
    
    answered_all = True
    for i, q in enumerate(questions):
        q_id = q.get("id", i)
        q["id"] = q_id
        
        st.markdown(f'<div class="q-number">QUESTION {i+1}</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="q-text">{q["question"]}</div>', unsafe_allow_html=True)
        
        badge_class = f"badge-{q['type'].replace('_', '')}"
        st.markdown(f'<span class="badge {badge_class}">{q["type"].upper()}</span>', unsafe_allow_html=True)
        
        ans_key = f"ans_{q_id}"
        if q["type"] == "mcq":
            st.session_state["user_answers"][str(q_id)] = st.radio("Option", options=q.get("options", []), key=ans_key, index=None, label_visibility="collapsed")
        elif q["type"] == "true_false":
            st.session_state["user_answers"][str(q_id)] = st.radio("T/F", options=["True", "False"], key=ans_key, index=None, label_visibility="collapsed")
        else:
            st.session_state["user_answers"][str(q_id)] = st.text_input("Answer", key=ans_key, placeholder="Type here...", label_visibility="collapsed")
            
        if not st.session_state["user_answers"].get(str(q_id)):
            answered_all = False
        st.markdown("<br>", unsafe_allow_html=True)

    st.markdown("<hr>", unsafe_allow_html=True)
    
    if st.button("📊 Submit Level Results", width="stretch"):
        if not answered_all:
            st.error("Please answer all questions before submitting.")
            return
            
        answered_data = {}
        correct_count = 0
        for q in questions:
            user_ans = str(st.session_state["user_answers"].get(str(q["id"]), "")).strip()
            correct_ans = str(q["answer"]).strip()
            is_correct = (user_ans.lower() == correct_ans.lower())
            if is_correct: correct_count += 1
            answered_data[str(q["id"])] = {"selected": user_ans, "correct": is_correct}
        
        total_count = len(questions)
        score_pct = round(correct_count / total_count * 100)
        
        save_session(topic, questions, answered_data, time_limit=time_limit, status=f"Level {level} - {score_pct}%")
        
        if score_pct == 100:
            st.balloons()
            if level == "Easy":
                st.success("🎯 PERFECT! Easy mastered. Leveling up to Medium...")
                new_level = "Medium"
            elif level == "Medium":
                st.success("🔥 INCREDIBLE! Medium mastered. Leveling up to Hard...")
                new_level = "Hard"
            else:
                st.success("👑 MASTER! Hard level conquered!")
                st.balloons()
                st.markdown("### Congratulations! You are now a Topic Master! 🎉")
                if st.button("Finish Session"):
                    st.session_state["page"] = "progress"
                    st.rerun()
                return

            with st.spinner(f"Generating {new_level} questions..."):
                new_qs = generate_questions(
                    text=st.session_state["source_text"],
                    num_qs=st.session_state["num_qs"],
                    difficulty=new_level,
                    q_types=st.session_state["q_types"],
                    provider=st.session_state.get("api_provider"),
                    api_key=st.session_state.get("api_key")
                )
                st.session_state["current_practice_questions"] = new_qs
                st.session_state["current_level"] = new_level
                st.session_state["attempts"] = 0
                st.session_state["user_answers"] = {}
                st.rerun()
        else:
            st.session_state["attempts"] += 1
            if st.session_state["attempts"] < 2:
                st.warning(f"Score: {score_pct}%. You need 100% to progress.")
                if st.button("🔄 Retake Level"):
                    st.session_state["user_answers"] = {}
                    st.rerun()
            else:
                st.error(f"Score: {score_pct}%. You've struggled with this level twice.")
                st.info("Redirecting you to Spaced Repetition for coaching and mistake analysis. We'll boost your confidence there!")
                time.sleep(3)
                st.session_state["review_mode"] = "immediate"
                st.session_state["page"] = "review"
                st.rerun()

        for i, q in enumerate(questions):
            res = answered_data[str(q["id"])]
            with st.expander(f"Q{i+1}: {'✅' if res['correct'] else '❌'}"):
                st.write(f"**Question:** {q['question']}")
                st.write(f"**Your Answer:** {res['selected']}")
                st.write(f"**Correct Answer:** {q['answer']}")
                
                if not res["correct"]:
                    st.markdown("<br>", unsafe_allow_html=True)
                    if f"practice_ai_cache_{q['id']}" not in st.session_state:
                        if st.button(f"🧠 AI Analyze My Mistake", key=f"btn_ai_{q['id']}"):
                            with st.spinner("AI is analyzing..."):
                                try:
                                    from utils.ai_generator import analyze_mistake
                                    analysis = analyze_mistake(
                                        question=q["question"],
                                        correct_answer=q["answer"],
                                        user_answer=res["selected"],
                                        topic=topic,
                                        provider=st.session_state.get("api_provider"),
                                        api_key=st.session_state.get("api_key")
                                    )
                                    st.session_state[f"practice_ai_cache_{q['id']}"] = analysis
                                    st.rerun()
                                except Exception as e:
                                    st.error(f"Error: {e}")
                    
                    if f"practice_ai_cache_{q['id']}" in st.session_state:
                        st.markdown(f'<div class="exp-box"><strong>🧠 AI Master Analysis:</strong><br><br>{st.session_state[f"practice_ai_cache_{q["id"]}"]}</div>', unsafe_allow_html=True)

                if q.get("explanation"): 
                    st.info(f"Quick Tip: {q['explanation']}")
