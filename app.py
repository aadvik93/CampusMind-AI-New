"""CampusMind AI: Multi-Agent Intelligent Campus Assistant Using Symbolic AI and Knowledge Representation.

Course: Symbolic AI and Knowledge Representation (R1UC548B) - 2026
"""
import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import json

from knowledge.knowledge_base import KnowledgeBase
from knowledge.semantic_network import CampusSemanticNetwork
from knowledge.rule_engine import RuleEngine
from agents.academic_agent import AcademicAgent
from agents.attendance_agent import AttendanceAgent
from agents.examination_agent import ExaminationAgent
from agents.career_agent import CareerAgent
from agents.coordinator_agent import CoordinatorAgent

# --- Streamlit Page Configuration ---
st.set_page_config(
    page_title="CampusMind AI - Symbolic Multi-Agent Assistant",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- Modern Light Executive SaaS Theme CSS ---
st.markdown("""
<style>
    /* Clean Light Background */
    .stApp {
        background-color: #F8FAFC;
        color: #0F172A;
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
    }
    
    /* Top Bar Header */
    .campusmind-header {
        background: linear-gradient(135deg, #1E3A8A 0%, #2563EB 100%);
        padding: 1.3rem 1.8rem;
        border-radius: 12px;
        border: 1px solid #BFDBFE;
        margin-bottom: 1.5rem;
        box-shadow: 0 4px 14px rgba(37, 99, 235, 0.15);
    }
    
    /* Metric Cards */
    .metric-card {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 10px;
        padding: 1.2rem;
        box-shadow: 0 1px 4px rgba(0,0,0,0.06);
        transition: transform 0.2s ease, border-color 0.2s ease, box-shadow 0.2s ease;
    }
    .metric-card:hover {
        border-color: #2563EB;
        box-shadow: 0 4px 12px rgba(37, 99, 235, 0.1);
        transform: translateY(-2px);
    }
    .metric-title {
        color: #64748B;
        font-size: 0.85rem;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        margin-bottom: 0.4rem;
        font-weight: 600;
    }
    .metric-val {
        color: #0284C7;
        font-size: 1.8rem;
        font-weight: 700;
        line-height: 1.2;
    }
    .metric-sub {
        color: #64748B;
        font-size: 0.8rem;
        margin-top: 0.3rem;
    }
    
    /* Status Badges */
    .badge-eligible {
        background-color: #ECFDF5;
        color: #065F46;
        border: 1px solid #A7F3D0;
        padding: 4px 10px;
        border-radius: 20px;
        font-weight: 600;
        font-size: 0.8rem;
    }
    .badge-warning {
        background-color: #FFFBEB;
        color: #92400E;
        border: 1px solid #FDE68A;
        padding: 4px 10px;
        border-radius: 20px;
        font-weight: 600;
        font-size: 0.8rem;
    }
    .badge-danger {
        background-color: #FEF2F2;
        color: #991B1B;
        border: 1px solid #FECACA;
        padding: 4px 10px;
        border-radius: 20px;
        font-weight: 600;
        font-size: 0.8rem;
    }
    
    /* Demo Tag Banner */
    .demo-banner {
        background: #EFF6FF;
        border-left: 4px solid #2563EB;
        border: 1px solid #DBEAFE;
        padding: 9px 14px;
        border-radius: 6px;
        font-size: 0.84rem;
        color: #1E40AF;
        margin-bottom: 1.2rem;
    }
</style>
""", unsafe_allow_html=True)


# --- Load System Singletons ---
@st.cache_resource
def load_campusmind_system():
    import importlib
    import knowledge.knowledge_base
    importlib.reload(knowledge.knowledge_base)
    from knowledge.knowledge_base import KnowledgeBase

    kb = KnowledgeBase()
    depts = kb.get_all_departments() if hasattr(kb, "get_all_departments") else {}
    fac = kb.get_all_faculty() if hasattr(kb, "get_all_faculty") else {}

    sem_net = CampusSemanticNetwork(
        courses_data=kb.get_all_courses(),
        careers_data=kb.get_all_careers(),
        departments_data=depts,
        faculty_data=fac,
    )
    rule_engine = RuleEngine(kb.get_rules())

    acad_agent = AcademicAgent(kb, sem_net)
    att_agent = AttendanceAgent(kb)
    exam_agent = ExaminationAgent(kb, rule_engine)
    career_agent = CareerAgent(kb, sem_net, rule_engine)

    coordinator = CoordinatorAgent(
        kb=kb,
        academic_agent=acad_agent,
        attendance_agent=att_agent,
        examination_agent=exam_agent,
        career_agent=career_agent
    )
    return kb, sem_net, rule_engine, coordinator

kb, sem_net, rule_engine, coordinator = load_campusmind_system()


# --- SIDEBAR: Navigation & Working Memory ---
st.sidebar.markdown("""
<div style="text-align: center; padding: 0.5rem 0 1rem 0;">
    <h2 style="color: #0284C7; margin: 0; font-size: 1.5rem; letter-spacing: -0.5px;">CampusMind AI</h2>
    <p style="color: #64748B; font-size: 0.78rem; margin: 4px 0 0 0;">Intelligent Campus Assistant</p>
</div>
""", unsafe_allow_html=True)

nav_page = st.sidebar.radio(
    "Navigation Menu",
    [
        "📊 Dashboard",
        "🤖 AI Campus Assistant",
        "📈 Attendance Center",
        "📋 Examination Eligibility",
        "📚 Academic Information",
        "💼 Career Guidance",
        "🕸️ Knowledge Graph Explorer",
        "🕹️ Agent Control Center",
        "🔬 Reasoning Explorer",
        "🛡️ Admin Panel"
    ],
    label_visibility="collapsed"
)

st.sidebar.markdown("---")
st.sidebar.markdown("<p style='font-size: 0.8rem; font-weight: 600; color: #94A3B8; text-transform: uppercase;'>👤 Active Working Memory (Student)</p>", unsafe_allow_html=True)

student_ids = kb.get_all_student_ids()
selected_stu_id = st.sidebar.selectbox(
    "Select Student Profile:",
    student_ids,
    format_func=lambda sid: f"{sid} - {kb.get_student(sid)['name']} ({kb.get_student(sid)['attendance']['overall_percentage']}%)"
)
student = kb.get_student(selected_stu_id)

st.sidebar.markdown(f"""
<div style="background: #FFFFFF; padding: 12px; border-radius: 8px; border: 1px solid #E2E8F0; font-size: 0.83rem; color: #0F172A; box-shadow: 0 1px 3px rgba(0,0,0,0.05);">
    <div><b>Name:</b> {student['name']}</div>
    <div><b>Dept:</b> {student['department']} | <b>Sem:</b> {student['semester']}</div>
    <div><b>CGPA:</b> <span style="color: #0284C7; font-weight: 600;">{student['cgpa']}</span></div>
    <div><b>Attendance:</b> <span style="color: #059669; font-weight: 600;">{student['attendance']['overall_percentage']}%</span></div>
    <div><b>Fees Cleared:</b> {'✅ Yes' if student['fees_cleared'] else '❌ Dues Pending'}</div>
    <div><b>Medical Exemption:</b> {'🏥 Submitted' if student['medical_certificate_submitted'] else 'None'}</div>
</div>
""", unsafe_allow_html=True)

# Live Toggle Switch in Sidebar
st.sidebar.markdown("---")
st.sidebar.markdown("<p style='font-size: 0.8rem; font-weight: 600; color: #94A3B8; text-transform: uppercase;'>⚡ Viva Live Fact Overrides</p>", unsafe_allow_html=True)
med_toggle = st.sidebar.checkbox("Medical Certificate Submitted", value=student["medical_certificate_submitted"])
fee_toggle = st.sidebar.checkbox("Semester Fees Cleared", value=student["fees_cleared"])

if med_toggle != student["medical_certificate_submitted"]:
    kb.update_student_attribute(selected_stu_id, "medical_certificate_submitted", med_toggle)
    st.sidebar.success("Fact updated in working memory!")

if fee_toggle != student["fees_cleared"]:
    kb.update_student_attribute(selected_stu_id, "fees_cleared", fee_toggle)
    st.sidebar.success("Fact updated in working memory!")

st.sidebar.markdown("---")
st.sidebar.caption("CampusMind AI • Symbolic AI & Knowledge Representation")


# ==============================================================================
# PAGE 1: DASHBOARD
# ==============================================================================
if nav_page == "📊 Dashboard":
    st.markdown("""
    <div class="campusmind-header">
        <h1 style="color: #F8FAFC; margin: 0; font-size: 1.8rem;">🎓 CampusMind AI Executive Dashboard</h1>
        <p style="color: #E0F2FE; margin: 0.3rem 0 0 0; font-size: 0.95rem;">
            Your Intelligent Campus. One Unified Assistant.
        </p>
    </div>
    <div class="demo-banner">
        ⚠️ <b>Demonstration Academic System:</b> All statistics and student facts reflect authorized sample data for course verification.
    </div>
    """, unsafe_allow_html=True)

    all_students = kb.get_all_students()
    all_courses = kb.get_all_courses()
    all_faculty = kb.get_all_faculty()
    all_rules = kb.get_rules()

    # Executive Metrics
    m1, m2, m3, m4 = st.columns(4)
    with m1:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">Enrolled Students</div>
            <div class="metric-val">{len(all_students)}</div>
            <div class="metric-sub">Across CSE, IT & Mathematics</div>
        </div>
        """, unsafe_allow_html=True)
    with m2:
        avg_att = sum(s["attendance"]["overall_percentage"] for s in all_students.values()) / len(all_students)
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">Campus Average Attendance</div>
            <div class="metric-val">{avg_att:.1f}%</div>
            <div class="metric-sub">Mandatory cutoff: 75.0%</div>
        </div>
        """, unsafe_allow_html=True)
    with m3:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">Production Rules Active</div>
            <div class="metric-val">{len(all_rules)}</div>
            <div class="metric-sub">Forward & Backward Chaining</div>
        </div>
        """, unsafe_allow_html=True)
    with m4:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">Specialized AI Agents</div>
            <div class="metric-val">4 + 1</div>
            <div class="metric-sub">Coordinator + 4 Domain Agents</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # Charts: Attendance Distribution & Exam Eligibility Statuses
    c1, c2 = st.columns(2)

    with c1:
        st.markdown("#### 📊 Student Attendance Distribution")
        df_students = pd.DataFrame([
            {
                "ID": sid,
                "Name": s["name"],
                "Department": s["department"],
                "Attendance": s["attendance"]["overall_percentage"],
                "CGPA": s["cgpa"],
                "Backlogs": s["active_backlogs"]
            }
            for sid, s in all_students.items()
        ])
        fig_bar = px.bar(
            df_students,
            x="Name",
            y="Attendance",
            color="Attendance",
            color_continuous_scale=["#EF4444", "#F59E0B", "#10B981"],
            range_y=[0, 100],
            text="Attendance"
        )
        fig_bar.add_hline(y=75, line_dash="dash", line_color="#38BDF8", annotation_text="75% Statutory Cutoff")
        fig_bar.add_hline(y=65, line_dash="dot", line_color="#F59E0B", annotation_text="65% Condonation Limit")
        fig_bar.update_layout(
            template="plotly_white",
            paper_bgcolor="#FFFFFF",
            plot_bgcolor="#FFFFFF",
            font=dict(color="#0F172A"),
            margin=dict(t=20, b=20, l=20, r=20),
            height=320
        )
        st.plotly_chart(fig_bar, use_container_width=True)

    with c2:
        st.markdown("#### 📋 Examination Eligibility Breakdown")
        status_counts = {"Eligible": 0, "Conditional (Medical)": 0, "Fee Hold": 0, "Debarred": 0}
        for s in all_students.values():
            pct = s["attendance"]["overall_percentage"]
            fees = s["fees_cleared"]
            med = s["medical_certificate_submitted"]

            if pct >= 75.0 and fees:
                status_counts["Eligible"] += 1
            elif pct >= 65.0 and med and fees:
                status_counts["Conditional (Medical)"] += 1
            elif pct >= 75.0 and not fees:
                status_counts["Fee Hold"] += 1
            else:
                status_counts["Debarred"] += 1

        fig_pie = px.pie(
            values=list(status_counts.values()),
            names=list(status_counts.keys()),
            color=list(status_counts.keys()),
            color_discrete_map={
                "Eligible": "#10B981",
                "Conditional (Medical)": "#0284C7",
                "Fee Hold": "#F59E0B",
                "Debarred": "#EF4444"
            },
            hole=0.45
        )
        fig_pie.update_layout(
            template="plotly_white",
            paper_bgcolor="#FFFFFF",
            font=dict(color="#0F172A"),
            margin=dict(t=20, b=20, l=20, r=20),
            height=320
        )
        st.plotly_chart(fig_pie, use_container_width=True)

    # Recent Audit Log Trail
    st.markdown("#### 📜 Recent System Decision Trail (Audit Logs)")
    logs = kb.get_audit_logs(limit=6)
    if logs:
        st.dataframe(pd.DataFrame(logs)[["timestamp", "actor", "action", "details"]], use_container_width=True)
    else:
        st.info("No audit transactions logged yet.")


# ==============================================================================
# PAGE 2: AI CAMPUS ASSISTANT
# ==============================================================================
elif nav_page == "🤖 AI Campus Assistant":
    st.markdown("""
    <div class="campusmind-header">
        <h1 style="color: #F8FAFC; margin: 0; font-size: 1.8rem;">🤖 Conversational Campus Assistant</h1>
        <p style="color: #38BDF8; margin: 0.3rem 0 0 0; font-size: 0.95rem;">
            Natural Language Query Interface with Transparent Multi-Agent Reasoning & Rule Traces
        </p>
    </div>
    """, unsafe_allow_html=True)

    c_query, c_presets = st.columns([3, 2])

    with c_presets:
        st.markdown("**⚡ Quick Example Viva Queries:**")
        preset_list = [
            "Select an illustrative query...",
            "My attendance is 72%. Am I eligible for the semester examination?",
            "How many consecutive classes must I attend to reach 75%?",
            "Can I enroll in CS601 Artificial Intelligence? Have I cleared prerequisites?",
            "What subjects do I have this semester and who are the professors?",
            "What skills do I need for a Data Scientist career and what courses bridge my gap?",
            "Explain why my hall ticket is held or if I am debarred.",
            "Give me a complete campus academic, attendance, and placement audit."
        ]
        chosen_preset = st.selectbox("Preset Query Selection:", preset_list, label_visibility="collapsed")

    with c_query:
        default_q = chosen_preset if chosen_preset != preset_list[0] else "My attendance is 72%. Am I eligible for the semester examination?"
        input_query = st.text_input("Enter natural language query:", value=default_q)

    btn_ask = st.button("🚀 Process Query with Multi-Agent Engine", type="primary", use_container_width=True)

    if btn_ask or chosen_preset != preset_list[0]:
        with st.spinner("Coordinator Agent is classifying intent, delegating, and inferring..."):
            ctx = {"query": input_query, "student_id": selected_stu_id}
            result = coordinator.process(ctx)

        # 1. Multi-Agent Delegation Steps
        st.markdown("### 🔄 Multi-Agent Dispatch & Collaboration Trail")
        deleg_steps = result.get("delegation_steps", [])
        if deleg_steps:
            cols = st.columns(len(deleg_steps))
            for i, step in enumerate(deleg_steps):
                with cols[i]:
                    st.info(f"**{step['agent']}**\n\n*{step['action']}*")

        st.markdown("---")

        # 2. Final Explainable Answer
        final_ans = result["final_answer"]
        st.markdown(final_ans["markdown_text"])

        # 3. Transparent Explainable AI Panels
        st.markdown("<br>", unsafe_allow_html=True)
        with st.expander("🔍 **Explainable AI: Production Rules & Logic Derivations**", expanded=True):
            r_col1, r_col2 = st.columns(2)

            with r_col1:
                st.markdown("#### 🎯 Rules Applied")
                if final_ans.get("rules_applied"):
                    for r in final_ans["rules_applied"]:
                        st.success(f"**Rule Fired:** {r}")
                else:
                    st.write("No production rules matched or needed.")

                st.markdown("#### 🧠 Step-by-Step Reasoning Trail")
                for item in final_ans.get("reasoning_trail", []):
                    st.write(f"• {item}")

            with r_col2:
                st.markdown("#### 📡 Inter-Agent Communication Logs")
                logs_display = result["coordinator_logs"]
                for ag_name, ag_payload in result["agent_responses"].items():
                    logs_display.extend(ag_payload.get("logs", []))

                for l in logs_display:
                    st.caption(f"`[{l.get('timestamp')}]` **{l.get('agent')}** ({l.get('role')}): {l.get('message')}")


# ==============================================================================
# PAGE 3: ATTENDANCE CENTER
# ==============================================================================
elif nav_page == "📈 Attendance Center":
    st.markdown("""
    <div class="campusmind-header">
        <h1 style="color: #F8FAFC; margin: 0; font-size: 1.8rem;">📈 Attendance Analytics & Recovery Center</h1>
        <p style="color: #38BDF8; margin: 0.3rem 0 0 0; font-size: 0.95rem;">
            Statutory percentage tracking, recovery equations, and what-if simulation modeling.
        </p>
    </div>
    """, unsafe_allow_html=True)

    att_info = student["attendance"]
    overall_pct = att_info["overall_percentage"]
    att_classes = att_info["attended_classes"]
    tot_classes = att_info["total_classes"]

    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">Aggregate Attendance</div>
            <div class="metric-val">{overall_pct:.1f}%</div>
            <div class="metric-sub">{att_classes} attended / {tot_classes} total</div>
        </div>
        """, unsafe_allow_html=True)
    with c2:
        classes_needed = coordinator.attendance_agent.calculate_classes_needed(att_classes, tot_classes, 0.75)
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">Classes Needed for 75%</div>
            <div class="metric-val">{classes_needed}</div>
            <div class="metric-sub">Consecutive attendance without absence</div>
        </div>
        """, unsafe_allow_html=True)
    with c3:
        safe_misses = coordinator.attendance_agent.calculate_safe_misses(att_classes, tot_classes, 0.75)
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">Safe Margin (Bunkable)</div>
            <div class="metric-val">{safe_misses}</div>
            <div class="metric-sub">Classes can miss while staying >= 75%</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # Subject-wise attendance table & Gauge
    col_t, col_g = st.columns([3, 2])

    with col_t:
        st.markdown("#### 📚 Subject-wise Attendance Breakdown")
        records = []
        for ccode, cdata in att_info.get("courses", {}).items():
            records.append({
                "Subject Code": ccode,
                "Subject Name": cdata["name"],
                "Attended": cdata["attended"],
                "Total Classes": cdata["total"],
                "Percentage": f"{cdata['percentage']}%",
                "Status": "✅ Compliant" if cdata["percentage"] >= 75.0 else ("⚠️ Shortage" if cdata["percentage"] >= 65.0 else "❌ Critical")
            })
        st.dataframe(pd.DataFrame(records), use_container_width=True)

    with col_g:
        st.markdown("#### 🎯 Attendance Gauge")
        fig_gauge = go.Figure(go.Indicator(
            mode="gauge+number",
            value=overall_pct,
            domain={'x': [0, 1], 'y': [0, 1]},
            title={'text': "Aggregate Attendance", 'font': {'color': '#0F172A', 'size': 14}},
            gauge={
                'axis': {'range': [0, 100], 'tickcolor': "#64748B"},
                'bar': {'color': "#0284C7"},
                'bgcolor': "#F8FAFC",
                'borderwidth': 1.5,
                'bordercolor': "#E2E8F0",
                'steps': [
                    {'range': [0, 65], 'color': '#FEE2E2'},
                    {'range': [65, 75], 'color': '#FEF3C7'},
                    {'range': [75, 100], 'color': '#D1FAE5'}
                ],
                'threshold': {
                    'line': {'color': "#DC2626", 'width': 3},
                    'thickness': 0.8,
                    'value': 75.0
                }
            }
        ))
        fig_gauge.update_layout(paper_bgcolor="#FFFFFF", font={'color': "#0F172A"}, height=260, margin=dict(t=30, b=10, l=30, r=30))
        st.plotly_chart(fig_gauge, use_container_width=True)

    st.markdown("---")
    # What-if Simulation Tool
    st.markdown("### 🔮 Interactive What-If Attendance Simulator")
    st.markdown(
        "Model future scenarios: *If I attend $N$ upcoming classes or miss $M$ classes, what will my percentage be?*"
    )
    sim_col1, sim_col2 = st.columns(2)
    with sim_col1:
        f_att = st.slider("Hypothetical Upcoming Classes Attended:", min_value=0, max_value=50, value=12, step=1)
    with sim_col2:
        f_miss = st.slider("Hypothetical Upcoming Classes Missed:", min_value=0, max_value=20, value=0, step=1)

    sim_res = coordinator.attendance_agent.simulate_what_if(att_classes, tot_classes, f_att, f_miss)

    res_c1, res_c2, res_c3 = st.columns(3)
    with res_c1:
        st.metric("Current Percentage", f"{sim_res['initial_percentage']}%")
    with res_c2:
        st.metric("Projected Percentage", f"{sim_res['projected_percentage']}%", delta=f"{sim_res['delta_percentage']}%")
    with res_c3:
        st.metric("Eligibility Status", "ELIGIBLE (>=75%)" if sim_res["meets_75_target"] else "SHORTAGE (<75%)")


# ==============================================================================
# PAGE 4: EXAMINATION ELIGIBILITY
# ==============================================================================
elif nav_page == "📋 Examination Eligibility":
    st.markdown("""
    <div class="campusmind-header">
        <h1 style="color: #F8FAFC; margin: 0; font-size: 1.8rem;">📋 Semester Examination Eligibility & Ordinances</h1>
        <p style="color: #38BDF8; margin: 0.3rem 0 0 0; font-size: 0.95rem;">
            Symbolic production rule evaluation, internal assessment verification, and hall ticket issuance.
        </p>
    </div>
    """, unsafe_allow_html=True)

    with st.spinner("Evaluating statutory examination rules..."):
        ctx = {"student": student, "student_id": selected_stu_id}
        exam_eval = coordinator.examination_agent.process(ctx)

    # Result Header Card
    is_elig = exam_eval.get("exam_eligible", False)
    stat = exam_eval.get("status", "UNKNOWN")

    st.markdown(f"""
    <div style="background: {'rgba(16, 185, 129, 0.1)' if is_elig else 'rgba(239, 68, 68, 0.1)'}; border: 1px solid {'#10B981' if is_elig else '#EF4444'}; border-radius: 10px; padding: 1.2rem; margin-bottom: 1.5rem;">
        <h2 style="color: {'#10B981' if is_elig else '#EF4444'}; margin: 0;">Verdict: {stat}</h2>
        <p style="margin: 0.4rem 0 0 0; font-size: 1rem; color: #E2E8F0;">
            <b>Hall Ticket Status:</b> <code>{exam_eval.get('hall_ticket_status')}</code> | <b>Rule Fired:</b> <code>{exam_eval.get('rule_applied')}</code>
        </p>
        <p style="margin: 0.4rem 0 0 0; font-size: 0.95rem; color: #94A3B8;">
            <b>Reason:</b> {exam_eval.get('reason')}
        </p>
        <p style="margin: 0.4rem 0 0 0; font-size: 0.95rem; color: #38BDF8;">
            <b>Action Required:</b> {exam_eval.get('action_required')}
        </p>
    </div>
    """, unsafe_allow_html=True)

    # Criteria Checklist
    st.markdown("#### 📋 Statutory Ordinance Checklist")
    checklist = exam_eval.get("criteria_checklist", [])
    if checklist:
        df_check = pd.DataFrame(checklist)
        st.dataframe(df_check, use_container_width=True)

    # Chaining Explorer
    st.markdown("---")
    st.markdown("### 🧠 Symbolic Inference Engine Execution Traces")

    tab_fc, tab_bc = st.tabs(["⚡ Forward Chaining Trace", "🎯 Backward Chaining Proof Tree"])

    with tab_fc:
        st.markdown("Forward chaining starts with known facts and repeatedly matches rule antecedents:")
        traces = exam_eval.get("forward_chaining_traces", [])
        for t in traces:
            status_symbol = "✅ MATCHED" if t["matched"] else "❌ FAILED"
            with st.expander(f"Rule {t['rule_id']} - {t['rule_name']} ({status_symbol})"):
                st.write("**Antecedents Evaluated:**")
                st.json(t["conditions"])
                st.write("**Consequences:**")
                st.json(t["conclusion"])
                st.caption(f"Explanation: {t['reason']}")

    with tab_bc:
        st.markdown("Backward chaining takes the goal **`exam_eligible == True`** and recursively proves sub-goals:")
        proof = exam_eval.get("backward_chaining_proof", {})
        st.json(proof)


# ==============================================================================
# PAGE 5: ACADEMIC INFORMATION
# ==============================================================================
elif nav_page == "📚 Academic Information":
    st.markdown("""
    <div class="campusmind-header">
        <h1 style="color: #F8FAFC; margin: 0; font-size: 1.8rem;">📚 Academic Curriculum & Course Information</h1>
        <p style="color: #38BDF8; margin: 0.3rem 0 0 0; font-size: 0.95rem;">
            Course catalog, credits, prerequisites, syllabus modules, and faculty directory.
        </p>
    </div>
    """, unsafe_allow_html=True)

    courses = kb.get_all_courses()
    faculties = kb.get_all_faculty()

    col_select, col_details = st.columns([1, 2])

    with col_select:
        st.markdown("#### 📖 Select Course to Inspect")
        chosen_code = st.selectbox(
            "Course Code:",
            list(courses.keys()),
            format_func=lambda c: f"{c}: {courses[c]['name']}"
        )
        c_info = courses[chosen_code]

        st.markdown(f"""
        <div class="metric-card" style="margin-top: 1rem;">
            <div class="metric-title">{chosen_code}</div>
            <div style="font-size: 1.1rem; font-weight: 600; color: #F8FAFC;">{c_info['name']}</div>
            <div class="metric-sub">Department: {c_info.get('department')}</div>
            <div class="metric-sub">Credits: {c_info.get('credits')} | Semester: {c_info.get('semester')}</div>
            <div class="metric-sub">Instructor: {c_info.get('faculty_name', 'Faculty Staff')}</div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("---")
        st.markdown("**Test Prerequisite Check for Active Student:**")
        prereq_res = sem_net.check_prerequisites(chosen_code, student.get("completed_courses", []))
        if prereq_res["satisfied"]:
            st.success(f"✅ Student {selected_stu_id} is eligible to enroll!")
        else:
            st.error(f"❌ Blocked. Missing prerequisites: {', '.join(prereq_res['missing_prerequisites'])}")

    with col_details:
        st.markdown(f"#### 📘 Course Outline: {chosen_code} - {c_info['name']}")
        st.markdown(f"**Description:** {c_info.get('description', '')}")
        st.markdown(f"**Direct Prerequisites:** `{', '.join(c_info.get('prerequisites', [])) or 'None'}`")

        st.markdown("##### 📝 Syllabus Modules:")
        for i, mod in enumerate(c_info.get("syllabus_modules", [])):
            st.info(f"**Module {i+1}:** {mod}")

    st.markdown("---")
    st.markdown("#### 👨‍🏫 Department Faculty Directory")
    df_fac = pd.DataFrame([
        {
            "Faculty ID": fid,
            "Name": f["name"],
            "Designation": f["designation"],
            "Department": f["department_code"],
            "Office": f["office"],
            "Specialization": f["specialization"],
            "Email": f["email"]
        }
        for fid, f in faculties.items()
    ])
    st.dataframe(df_fac, use_container_width=True)


# ==============================================================================
# PAGE 6: CAREER GUIDANCE
# ==============================================================================
elif nav_page == "💼 Career Guidance":
    st.markdown("""
    <div class="campusmind-header">
        <h1 style="color: #F8FAFC; margin: 0; font-size: 1.8rem;">💼 Career & Placement Guidance Agent</h1>
        <p style="color: #38BDF8; margin: 0.3rem 0 0 0; font-size: 0.95rem;">
            Skill profile benchmarking, gap identification, placement tiers, and learning roadmaps.
        </p>
    </div>
    """, unsafe_allow_html=True)

    careers = kb.get_all_careers()
    target_career = st.selectbox("Select Target Career Track:", list(careers.keys()), index=list(careers.keys()).index(student.get("target_career", "Data Scientist")))

    ctx = {"student": student, "query": f"Career guidance for {target_career}"}
    career_res = coordinator.career_agent.process(ctx)
    skill_analysis = career_res.get("skill_analysis", {})

    col_m1, col_m2, col_m3 = st.columns(3)
    with col_m1:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">Placement Tier Clearance</div>
            <div class="metric-val">{career_res.get('placement_tier')}</div>
            <div class="metric-sub">Rule Applied: {career_res.get('rule_applied')}</div>
        </div>
        """, unsafe_allow_html=True)
    with col_m2:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">Skill Match Score</div>
            <div class="metric-val">{skill_analysis.get('match_percentage', 0)}%</div>
            <div class="metric-sub">Against {target_career} profile</div>
        </div>
        """, unsafe_allow_html=True)
    with col_m3:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">Missing Target Skills</div>
            <div class="metric-val">{len(skill_analysis.get('missing_skills', []))}</div>
            <div class="metric-sub">Skills required to bridge gap</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    c_skills, c_map = st.columns(2)
    with c_skills:
        st.markdown("#### 🛠️ Skill Breakdown")
        st.success(f"**Acquired Skills:** {', '.join(skill_analysis.get('acquired_skills', [])) or 'None'}")
        if skill_analysis.get("missing_skills"):
            st.error(f"**Skill Gaps:** {', '.join(skill_analysis.get('missing_skills'))}")
        else:
            st.info("No skill gaps detected! Ready for target role.")

        rec_c = skill_analysis.get("recommended_courses", [])
        if rec_c:
            st.markdown("##### 📚 Recommended Department Electives:")
            for rc in rec_c:
                st.write(f"• **{rc['code']} - {rc['name']}** (Semester {rc['semester']}, {rc['credits']} Credits)")

    with c_map:
        st.markdown("#### 🗺️ Suggested Career Roadmap")
        for step in career_res.get("roadmap", []):
            st.info(step)


# ==============================================================================
# PAGE 7: KNOWLEDGE GRAPH EXPLORER
# ==============================================================================
elif nav_page == "🕸️ Knowledge Graph Explorer":
    st.markdown("""
    <div class="campusmind-header">
        <h1 style="color: #F8FAFC; margin: 0; font-size: 1.8rem;">🕸️ Semantic Knowledge Graph Explorer</h1>
        <p style="color: #38BDF8; margin: 0.3rem 0 0 0; font-size: 0.95rem;">
            Interactive NetworkX & Plotly Semantic Network with Typed Entities and Ontological Relations
        </p>
    </div>
    """, unsafe_allow_html=True)

    f1, f2, f3 = st.columns([1, 1, 2])
    with f1:
        type_filter = st.selectbox("Filter Entity Type:", ["ALL", "Course", "Department", "Faculty", "Career", "Skill"])
    with f2:
        rel_filter = st.selectbox("Filter Relation:", ["ALL", "PREREQUISITE_FOR", "OFFERED_BY", "TAUGHT_BY", "REQUIRES_SKILL", "TEACHES_SKILL", "RECOMMENDS_COURSE"])
    with f3:
        search_kw = st.text_input("Search Node by Keyword:", "")

    fig_net = sem_net.generate_plotly_network(
        filter_type=type_filter,
        filter_relation=rel_filter,
        search_query=search_kw
    )
    st.plotly_chart(fig_net, use_container_width=True)

    st.markdown("""
    <div style="background: #FFFFFF; padding: 12px; border-radius: 8px; border: 1px solid #E2E8F0; font-size: 0.85rem; color: #0F172A; box-shadow: 0 1px 3px rgba(0,0,0,0.05);">
        <b>Legend:</b> 
        <span style="color: #0284C7; font-weight: 600;">● Course</span> &nbsp;|&nbsp; 
        <span style="color: #10B981; font-weight: 600;">● Department</span> &nbsp;|&nbsp; 
        <span style="color: #8B5CF6; font-weight: 600;">● Faculty</span> &nbsp;|&nbsp; 
        <span style="color: #EF4444; font-weight: 600;">● Career</span> &nbsp;|&nbsp; 
        <span style="color: #F59E0B; font-weight: 600;">● Skill</span>
    </div>
    """, unsafe_allow_html=True)


# ==============================================================================
# PAGE 8: AGENT CONTROL CENTER
# ==============================================================================
elif nav_page == "🕹️ Agent Control Center":
    st.markdown("""
    <div class="campusmind-header">
        <h1 style="color: #F8FAFC; margin: 0; font-size: 1.8rem;">🕹️ Agent Control Center & Live Status</h1>
        <p style="color: #38BDF8; margin: 0.3rem 0 0 0; font-size: 0.95rem;">
            Inspect multi-agent dispatch states, inter-agent message buses, and coordination logs.
        </p>
    </div>
    """, unsafe_allow_html=True)

    agents = [
        {"name": coordinator.name, "role": coordinator.role, "status": "ACTIVE", "desc": coordinator.description},
        {"name": coordinator.attendance_agent.name, "role": coordinator.attendance_agent.role, "status": "READY", "desc": coordinator.attendance_agent.description},
        {"name": coordinator.examination_agent.name, "role": coordinator.examination_agent.role, "status": "READY", "desc": coordinator.examination_agent.description},
        {"name": coordinator.academic_agent.name, "role": coordinator.academic_agent.role, "status": "READY", "desc": coordinator.academic_agent.description},
        {"name": coordinator.career_agent.name, "role": coordinator.career_agent.role, "status": "READY", "desc": coordinator.career_agent.description},
    ]

    st.markdown("#### 🤖 Registered Agent Fleet")
    for ag in agents:
        with st.expander(f"🔹 {ag['name']} - {ag['role']} ({ag['status']})", expanded=True):
            st.write(f"**Mission:** {ag['desc']}")
            st.caption(f"Status: {ag['status']} | Protocol: Local Memory Passing | Working Memory: Shared KB")


# ==============================================================================
# PAGE 9: REASONING EXPLORER
# ==============================================================================
elif nav_page == "🔬 Reasoning Explorer":
    st.markdown("""
    <div class="campusmind-header">
        <h1 style="color: #F8FAFC; margin: 0; font-size: 1.8rem;">🔬 Symbolic Reasoning & Inference Explorer</h1>
        <p style="color: #38BDF8; margin: 0.3rem 0 0 0; font-size: 0.95rem;">
            Direct interactive execution of Forward Chaining and Backward Chaining algorithms.
        </p>
    </div>
    """, unsafe_allow_html=True)

    tab_fc_run, tab_bc_run = st.tabs(["⚡ Run Forward Chaining", "🎯 Run Backward Chaining"])

    with tab_fc_run:
        st.markdown("#### Forward Chaining Inference Engine")
        st.markdown("Start with the active student's facts in working memory and infer all conclusions:")

        active_facts = {
            "student_id": student["student_id"],
            "attendance_percentage": student["attendance"]["overall_percentage"],
            "internal_marks": student["internal_marks"]["average_internal"],
            "fees_cleared": student["fees_cleared"],
            "medical_certificate_submitted": student["medical_certificate_submitted"],
            "active_backlogs": student["active_backlogs"],
            "cgpa": student["cgpa"]
        }
        st.json(active_facts)

        if st.button("🚀 Fire Forward Chaining Engine", type="primary"):
            fc_out = rule_engine.forward_chain(active_facts)
            st.success(f"Forward Chaining Complete! Fired {fc_out['fired_rules_count']} rule(s).")
            st.write("**Final Working Memory Inferred:**")
            st.json(fc_out["final_working_memory"])

    with tab_bc_run:
        st.markdown("#### Backward Chaining Goal Prover")
        st.markdown("Provide a query hypothesis / goal and prove it recursively:")

        c_g1, c_g2 = st.columns(2)
        with c_g1:
            goal_key = st.selectbox("Goal Predicate Key:", ["exam_eligible", "placement_tier", "fees_cleared"])
        with c_g2:
            target_val = st.text_input("Target Value (True/False or String):", value="True")
            val_parsed = True if target_val.lower() == "true" else (False if target_val.lower() == "false" else target_val)

        if st.button("🎯 Prove Goal with Backward Chaining", type="primary"):
            active_facts = {
                "student_id": student["student_id"],
                "attendance_percentage": student["attendance"]["overall_percentage"],
                "internal_marks": student["internal_marks"]["average_internal"],
                "fees_cleared": student["fees_cleared"],
                "medical_certificate_submitted": student["medical_certificate_submitted"],
                "active_backlogs": student["active_backlogs"],
                "cgpa": student["cgpa"]
            }
            bc_node = rule_engine.backward_chain(goal_key, val_parsed, active_facts)
            st.write(f"**Proof Outcome:** `{bc_node.proved}`")
            st.write(f"**Explanation:** {bc_node.explanation}")
            st.json(bc_node.to_dict())


# ==============================================================================
# PAGE 10: ADMIN PANEL
# ==============================================================================
elif nav_page == "🛡️ Admin Panel":
    st.markdown("""
    <div class="campusmind-header">
        <h1 style="color: #F8FAFC; margin: 0; font-size: 1.8rem;">🛡️ Administrator Control Panel</h1>
        <p style="color: #38BDF8; margin: 0.3rem 0 0 0; font-size: 0.95rem;">
            Role-Based Access Control (RBAC): Student records management, rule configurations, and audit logs.
        </p>
    </div>
    """, unsafe_allow_html=True)

    admin_pwd = st.text_input("Enter Admin Security Passkey:", type="password")
    if admin_pwd == "campusmind_admin_2026":
        st.success("Authenticated as University Administrator (Role: CONTROLLER_OF_EXAMINATIONS)")

        tab_m_stu, tab_m_rules, tab_m_logs = st.tabs(["👥 Student Profiles", "📜 Production Rules", "📝 Audit Logs"])

        with tab_m_stu:
            st.markdown("#### Registered Student Records")
            stu_list = []
            for sid, s in kb.get_all_students().items():
                stu_list.append({
                    "ID": sid,
                    "Name": s["name"],
                    "Dept": s["department"],
                    "Sem": s["semester"],
                    "CGPA": s["cgpa"],
                    "Attendance": f"{s['attendance']['overall_percentage']}%",
                    "Fees": "Cleared" if s["fees_cleared"] else "Dues",
                    "Medical": "Yes" if s["medical_certificate_submitted"] else "No",
                })
            st.dataframe(pd.DataFrame(stu_list), use_container_width=True)

        with tab_m_rules:
            st.markdown("#### Production Rules Configuration")
            for r in kb.get_rules():
                st.code(f"Rule ID: {r['id']} | Category: {r['category']} | Priority: {r['priority']}\nConditions: {r['conditions']}\nConclusions: {r['conclusions']}\nExplanation: {r['explanation']}")

        with tab_m_logs:
            st.markdown("#### System Transaction Audit Logs")
            st.dataframe(pd.DataFrame(kb.get_audit_logs(limit=30)), use_container_width=True)

    else:
        if admin_pwd:
            st.error("Invalid security passkey.")
        else:
            st.info("Please enter the administrator passkey (`campusmind_admin_2026`) to access administrative management.")
