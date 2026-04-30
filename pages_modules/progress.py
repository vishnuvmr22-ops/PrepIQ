import streamlit as st
import plotly.express as px
import pandas as pd
from utils.database import get_progress_data, get_stats

def show():
    st.markdown('<div class="page-title">Mastery Analytics</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-sub">Comprehensive insights into your learning velocity, topic strengths, and performance trends.</div>', unsafe_allow_html=True)
    
    stats = get_stats()
    
    # Dashboard Cards
    c1, c2, c3, c4 = st.columns(4)
    with c1: st.metric("Mastery Level", f"{stats['avg_score']}%", help="Average score across all sessions")
    with c2: st.metric("Total Questions", stats["total_answered"], help="Questions attempted in total")
    with c3: st.metric("Active Topics", stats["sessions"], help="Unique study sessions completed")
    with c4: st.metric("Due for Review", stats["due_reviews"], help="Questions waiting in Spaced Repetition queue")
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    data = get_progress_data()
    
    if not data["dates"]:
        st.markdown(f'''
            <div style="background:#F8F9FA; border:3px dashed #1A202C; border-radius:32px; padding:100px 40px; text-align:center; margin-top:40px;">
                <div style="font-size:60px; margin-bottom:20px;">📊</div>
                <div style="font-size:24px; font-weight:800; color:#1A202C;">Your data is waiting to be born.</div>
                <div style="font-size:16px; color:#4A5568; margin-top:10px;">Start your first practice session to see your mastery growth here!</div>
            </div>
        ''', unsafe_allow_html=True)
        return
        
    df = pd.DataFrame(data)
    
    # ── Row 1: The Big Picture ──────────────────────────────────────────────
    col_main, col_side = st.columns([2, 1], gap="large")
    
    with col_main:
        st.markdown('<div class="section-label">Performance Velocity</div>', unsafe_allow_html=True)
        fig_score = px.line(
            df, x="dates", y="scores", markers=True,
            labels={"scores": "Mastery %", "dates": "Session"},
            template="plotly_white", color_discrete_sequence=["#1A202C"]
        )
        fig_score.update_layout(
            plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
            margin=dict(l=0, r=0, t=20, b=0),
            xaxis=dict(showgrid=True, gridcolor="#CBD5E0", tickfont=dict(color="#1A202C", size=12, weight=800)),
            yaxis=dict(range=[0, 105], showgrid=True, gridcolor="#CBD5E0", tickfont=dict(color="#1A202C", size=12, weight=800)),
            font=dict(family="Outfit", color="#1A202C", size=13)
        )
        fig_score.update_traces(line=dict(width=5), marker=dict(size=14, line=dict(color="#1A202C", width=3), color="#9F7AEA"))
        st.plotly_chart(fig_score, use_container_width=True, config={'displayModeBar': False})

    with col_side:
        st.markdown('<div class="section-label">Topic Balance</div>', unsafe_allow_html=True)
        # Radar Chart for Topic Mastery
        topic_avg = df.groupby("topics")["scores"].mean().reset_index()
        import plotly.graph_objects as go
        fig_radar = go.Figure(data=go.Scatterpolar(
            r=topic_avg['scores'],
            theta=topic_avg['topics'],
            fill='toself',
            fillcolor='rgba(159, 122, 234, 0.4)',
            line=dict(color='#9F7AEA', width=4),
            marker=dict(color='#1A202C', size=10)
        ))
        fig_radar.update_layout(
            polar=dict(
                radialaxis=dict(visible=True, range=[0, 100], gridcolor="#CBD5E0", tickfont=dict(color="#1A202C", size=10, weight=700)),
                angularaxis=dict(gridcolor="#CBD5E0", tickfont=dict(size=11, color="#1A202C", weight=800))
            ),
            showlegend=False,
            paper_bgcolor="rgba(0,0,0,0)",
            margin=dict(l=40, r=40, t=20, b=20),
            font=dict(family="Outfit", color="#1A202C")
        )
        st.plotly_chart(fig_radar, use_container_width=True, config={'displayModeBar': False})

    st.markdown("<br><hr>", unsafe_allow_html=True)

    # ── Row 2: Detailed Breakdown ──────────────────────────────────────────
    col_l, col_r = st.columns(2, gap="large")
    
    with col_l:
        st.markdown('<div class="section-label">Questions by Subject</div>', unsafe_allow_html=True)
        topic_counts = df.groupby("topics")["totals"].sum().reset_index().sort_values("totals", ascending=True)
        fig_topic = px.bar(
            topic_counts, x="totals", y="topics", orientation='h',
            template="plotly_white", color_discrete_sequence=["#7DA8D1"],
            text="totals" 
        )
        fig_topic.update_layout(
            plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
            margin=dict(l=0, r=0, t=20, b=0),
            font=dict(family="Outfit", color="#1A202C", size=14),
            xaxis=dict(gridcolor="#CBD5E0", tickfont=dict(color="#1A202C", weight=700), title_font=dict(size=14, color="#1A202C", weight=800)),
            yaxis=dict(gridcolor="#CBD5E0", tickfont=dict(color="#1A202C", weight=700), title_font=dict(size=14, color="#1A202C", weight=800))
        )
        fig_topic.update_traces(
            marker_line_color='#1A202C', marker_line_width=2,
            textposition='outside', textfont=dict(family="Outfit", size=14, color="#1A202C", weight=800)
        )
        st.plotly_chart(fig_topic, use_container_width=True, config={'displayModeBar': False})
        
    with col_r:
        st.markdown('<div class="section-label">Accuracy Dynamics</div>', unsafe_allow_html=True)
        fig_acc = px.scatter(
            df, x="totals", y="correct", size="scores",
            hover_name="topics", template="plotly_white",
            color_discrete_sequence=["#9F7AEA"],
            labels={"totals": "Volume", "correct": "Accuracy"}
        )
        fig_acc.update_layout(
            plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
            margin=dict(l=0, r=0, t=20, b=0),
            font=dict(family="Outfit", color="#1A202C", size=14),
            xaxis=dict(gridcolor="#CBD5E0", tickfont=dict(color="#1A202C", weight=700), title="Questions Answered", title_font=dict(color="#1A202C", weight=800)),
            yaxis=dict(gridcolor="#CBD5E0", tickfont=dict(color="#1A202C", weight=700), title="Correct Answers", title_font=dict(color="#1A202C", weight=800))
        )
        fig_acc.update_traces(
            marker=dict(line=dict(width=2, color='#1A202C')),
            hovertemplate="<b>Topic: %{hovertext}</b><br>Volume: %{x}<br>Correct: %{y}<extra></extra>"
        )
        st.plotly_chart(fig_acc, use_container_width=True, config={'displayModeBar': False})

    # Recent Sessions List
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown('<div class="section-label">Detailed Session Log</div>', unsafe_allow_html=True)
    recent = df.tail(8).iloc[::-1]
    for _, row in recent.iterrows():
        st.markdown(f"""
            <div style="background:#F8F9FA; border:2px solid #1A202C; border-radius:16px; padding:15px 25px; margin-bottom:12px; display:flex; justify-content:space-between; align-items:center;">
                <div>
                    <div style="font-weight:800; color:#1A202C; font-size:16px;">{row['topics']}</div>
                    <div style="font-size:12px; color:#4A5568; font-weight:600;">{row['dates']} — {row['totals']} Questions Total</div>
                </div>
                <div style="background:#9F7AEA; color:#1A202C; font-weight:800; padding:8px 15px; border-radius:10px; border:2px solid #1A202C; min-width:120px; text-align:center;">
                    {row['scores']}% Score
                </div>
            </div>
        """, unsafe_allow_html=True)
