"""
Trust & Safety Operations Dashboard — Live Dashboard (Streamlit + MySQL)
=========================================================================
This is a live, interactive dashboard that connects directly to the
MySQL database and displays T&S operational metrics in real time.

To run: streamlit run dashboard_app.py

This demonstrates:
- "Strong SQL skills: independently query data, build dashboards"
- "Comfortable using AI tools to prototype dashboards and scripts"
- "Investigate anomalies without waiting on a data team"
"""

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import mysql.connector
import pandas as pd

# ============================================================
# DATABASE CONNECTION
# Update these with your MySQL credentials
# ============================================================
MYSQL_HOST = 'localhost'
MYSQL_USER = 'root'
MYSQL_PASSWORD = 'YOUR_PASSWORD_HERE' 
DATABASE_NAME = 'ts_operations'

@st.cache_resource
def get_connection():
    return mysql.connector.connect(
        host=MYSQL_HOST,
        user=MYSQL_USER,
        password=MYSQL_PASSWORD,
        database=DATABASE_NAME
    )

def run_query(query):
    """Run a SQL query and return results as a pandas DataFrame."""
    conn = get_connection()
    return pd.read_sql(query, conn)

# ============================================================
# PAGE CONFIG
# ============================================================
st.set_page_config(
    page_title="T&S Operations Dashboard",
    page_icon="🛡️",
    layout="wide"
)

st.title("Trust & Safety Operations Dashboard")
st.caption("Platform integrity metrics — live from MySQL database | Expert marketplace T&S function")

# ============================================================
# TOP ROW: KEY METRICS
# ============================================================

# Pull key metrics via SQL
total_open = run_query("""
    SELECT COUNT(*) as count FROM cases
    WHERE status IN ('open', 'escalated')
""")['count'].iloc[0]

avg_ttd = run_query("""
    SELECT ROUND(AVG(time_to_decision_hours), 1) as avg_hours
    FROM screening_applications
    WHERE decision != 'pending'
""")['avg_hours'].iloc[0]

approval_rate = run_query("""
    SELECT ROUND(
        SUM(CASE WHEN decision = 'approved' THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 1
    ) as rate
    FROM screening_applications
    WHERE decision != 'pending'
""")['rate'].iloc[0]

appeal_overturn = run_query("""
    SELECT ROUND(
        SUM(CASE WHEN outcome = 'overturned' THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 1
    ) as rate
    FROM appeals
""")['rate'].iloc[0]

# Display metric cards
col1, col2, col3, col4 = st.columns(4)
col1.metric("Open Cases", int(total_open))
col2.metric("Avg Time-to-Decision", f"{avg_ttd}h")
col3.metric("Screening Approval Rate", f"{approval_rate}%")
col4.metric("Appeal Overturn Rate", f"{appeal_overturn}%",
            delta="Below 15% target" if appeal_overturn < 15 else "Above 15% target",
            delta_color="normal" if appeal_overturn < 15 else "inverse")

st.divider()

# ============================================================
# ROW 1: CASES BY SEVERITY + SCREENING FUNNEL
# ============================================================

left, right = st.columns(2)

with left:
    st.subheader("Open cases by severity")
    severity_df = run_query("""
        SELECT severity, COUNT(*) as count
        FROM cases
        WHERE status IN ('open', 'escalated')
        GROUP BY severity
        ORDER BY FIELD(severity, 'high', 'medium', 'low')
    """)
    colors = {'high': '#E24B4A', 'medium': '#EF9F27', 'low': '#1D9E75'}
    fig = go.Figure(go.Bar(
        y=severity_df['severity'].str.capitalize(),
        x=severity_df['count'],
        orientation='h',
        marker_color=[colors.get(s, '#888') for s in severity_df['severity']],
        text=severity_df['count'],
        textposition='outside'
    ))
    fig.update_layout(height=250, margin=dict(t=10, b=10, l=10, r=40),
                      xaxis_title="Cases", yaxis_title="")
    st.plotly_chart(fig, use_container_width=True)

with right:
    st.subheader("Expert screening funnel")
    funnel_df = run_query("""
        SELECT 'Applied' as stage, COUNT(*) as count FROM screening_applications
        UNION ALL
        SELECT 'Approved', COUNT(*) FROM screening_applications WHERE decision = 'approved'
        UNION ALL
        SELECT 'Active', COUNT(*) FROM experts WHERE status = 'active'
        UNION ALL
        SELECT 'Golden Pool', COUNT(*) FROM experts WHERE status = 'golden_pool'
    """)
    fig = go.Figure(go.Bar(
        x=funnel_df['stage'],
        y=funnel_df['count'],
        marker_color=['#85B7EB', '#5DCAA5', '#1D9E75', '#085041'],
        text=funnel_df['count'],
        textposition='outside'
    ))
    fig.update_layout(height=250, margin=dict(t=10, b=10, l=10, r=10),
                      yaxis_title="Experts")
    st.plotly_chart(fig, use_container_width=True)

# ============================================================
# ROW 2: CASE TYPES + ENFORCEMENT ACTIONS
# ============================================================

left2, right2 = st.columns(2)

with left2:
    st.subheader("Case type breakdown")
    case_df = run_query("""
        SELECT
            case_type,
            SUM(CASE WHEN status = 'resolved' THEN 1 ELSE 0 END) as resolved,
            SUM(CASE WHEN status IN ('open', 'escalated') THEN 1 ELSE 0 END) as open_count
        FROM cases
        GROUP BY case_type
        ORDER BY (resolved + open_count) DESC
    """)
    case_df['case_type'] = case_df['case_type'].str.replace('_', ' ').str.title()

    fig = go.Figure()
    fig.add_trace(go.Bar(x=case_df['case_type'], y=case_df['resolved'],
                         name='Resolved', marker_color='#1D9E75'))
    fig.add_trace(go.Bar(x=case_df['case_type'], y=case_df['open_count'],
                         name='Open', marker_color='#D85A30'))
    fig.update_layout(barmode='stack', height=300, margin=dict(t=10, b=10),
                      legend=dict(orientation='h', yanchor='bottom', y=1.02))
    st.plotly_chart(fig, use_container_width=True)

with right2:
    st.subheader("Enforcement actions by type")
    enforcement_df = run_query("""
        SELECT action_type, COUNT(*) as count
        FROM enforcement_actions
        GROUP BY action_type
        ORDER BY count DESC
    """)
    colors_enforce = {'suspended': '#E24B4A', 'removed': '#501313', 'warning': '#EF9F27'}
    fig = go.Figure(go.Bar(
        x=enforcement_df['action_type'].str.capitalize(),
        y=enforcement_df['count'],
        marker_color=[colors_enforce.get(a, '#888') for a in enforcement_df['action_type']],
        text=enforcement_df['count'],
        textposition='outside'
    ))
    fig.update_layout(height=300, margin=dict(t=10, b=10), yaxis_title="Actions")
    st.plotly_chart(fig, use_container_width=True)

# ============================================================
# ROW 3: TEAM PERFORMANCE + REJECTION REASONS
# ============================================================

left3, right3 = st.columns(2)

with left3:
    st.subheader("Team performance")
    team_df = run_query("""
        SELECT name, role, cases_this_week, qa_score
        FROM team_members
        ORDER BY cases_this_week DESC
    """)
    team_df['name'] = team_df['name'].str.replace('_', ' ')

    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=team_df['name'], y=team_df['cases_this_week'],
        name='Cases/Week', marker_color='#378ADD',
        text=team_df['cases_this_week'], textposition='outside'
    ))
    fig.update_layout(height=300, margin=dict(t=10, b=10), yaxis_title="Cases")
    st.plotly_chart(fig, use_container_width=True)

    # Show QA scores as a table below the chart
    st.caption("QA Scores")
    qa_display = team_df[['name', 'role', 'qa_score']].copy()
    qa_display.columns = ['Specialist', 'Role', 'QA Score (%)']
    st.dataframe(qa_display, hide_index=True, use_container_width=True)

with right3:
    st.subheader("Top screening rejection reasons")
    rejection_df = run_query("""
        SELECT rejection_reason, COUNT(*) as count
        FROM screening_applications
        WHERE decision = 'rejected' AND rejection_reason IS NOT NULL
        GROUP BY rejection_reason
        ORDER BY count DESC
    """)
    fig = go.Figure(go.Bar(
        y=rejection_df['rejection_reason'],
        x=rejection_df['count'],
        orientation='h',
        marker_color='#534AB7',
        text=rejection_df['count'],
        textposition='outside'
    ))
    fig.update_layout(height=300, margin=dict(t=10, b=10, l=10, r=40),
                      xaxis_title="Rejections")
    st.plotly_chart(fig, use_container_width=True)

# ============================================================
# ROW 4: APPEALS + ANOMALY FLAGS
# ============================================================

left4, right4 = st.columns(2)

with left4:
    st.subheader("Appeal outcomes")
    appeal_df = run_query("""
        SELECT outcome, COUNT(*) as count FROM appeals GROUP BY outcome
    """)
    fig = go.Figure(go.Pie(
        labels=appeal_df['outcome'].str.capitalize(),
        values=appeal_df['count'],
        marker_colors=['#E24B4A' if o == 'overturned' else '#1D9E75'
                       for o in appeal_df['outcome']],
        hole=0.5,
        textinfo='label+percent'
    ))
    fig.update_layout(height=300, margin=dict(t=10, b=10))
    st.plotly_chart(fig, use_container_width=True)

with right4:
    st.subheader("Anomaly flags — active experts")

    low_quality = run_query("""
        SELECT COUNT(*) as count FROM experts
        WHERE quality_score < 0.70 AND status IN ('active', 'golden_pool')
    """)['count'].iloc[0]

    high_risk = run_query("""
        SELECT COUNT(*) as count FROM experts
        WHERE risk_score = 'high' AND status IN ('active', 'golden_pool')
    """)['count'].iloc[0]

    fig = go.Figure(go.Bar(
        x=['Low Quality (<70%)', 'High Risk (Active)'],
        y=[int(low_quality), int(high_risk)],
        marker_color=['#D85A30', '#E24B4A'],
        text=[int(low_quality), int(high_risk)],
        textposition='outside'
    ))
    fig.update_layout(height=300, margin=dict(t=10, b=10), yaxis_title="Experts Flagged")
    st.plotly_chart(fig, use_container_width=True)

# ============================================================
# BOTTOM: FLAGGED EXPERTS TABLE
# ============================================================

st.divider()
st.subheader("Flagged experts requiring review")
st.caption("Active experts with quality score below 70% or high risk classification")

flagged_df = run_query("""
    SELECT
        e.expert_id,
        e.name,
        e.domain,
        e.country,
        e.quality_score,
        e.risk_score,
        e.status,
        COUNT(c.case_id) as open_cases
    FROM experts e
    LEFT JOIN cases c ON e.expert_id = c.expert_id
        AND c.status IN ('open', 'escalated')
    WHERE (e.quality_score < 0.70 OR e.risk_score = 'high')
        AND e.status IN ('active', 'golden_pool')
    GROUP BY e.expert_id, e.name, e.domain, e.country,
             e.quality_score, e.risk_score, e.status
    ORDER BY e.quality_score ASC
""")
flagged_df.columns = ['ID', 'Name', 'Domain', 'Country', 'Quality Score',
                       'Risk Score', 'Status', 'Open Cases']

st.dataframe(flagged_df, hide_index=True, use_container_width=True, height=400)

# ============================================================
# FOOTER
# ============================================================
st.divider()
st.caption("T&S Operations Dashboard | Built with SQL (MySQL) + Python (Streamlit, Plotly) | Kerrington Harvey, CFE")
