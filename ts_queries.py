"""
Trust & Safety Operations Dashboard — SQL Queries (MySQL)
==========================================================
These SQL queries pull operational metrics from the T&S database.
Each query maps to a specific T&S Manager responsibility.

Database: MySQL (ts_operations)
"""

import mysql.connector

# ============================================================
# UPDATE THESE WITH YOUR MYSQL CREDENTIALS
# ============================================================
MYSQL_HOST = 'localhost'
MYSQL_USER = 'root'
MYSQL_PASSWORD = 'YOUR_PASSWORD_HERE'  
DATABASE_NAME = 'ts_operations'

conn = mysql.connector.connect(
    host=MYSQL_HOST,
    user=MYSQL_USER,
    password=MYSQL_PASSWORD,
    database=DATABASE_NAME
)
cursor = conn.cursor()

# ============================================================
# QUERY 1: Open cases by severity tier
# JD: "risk severity tiers" and "review high-severity cases"
# ============================================================
print("=" * 60)
print("QUERY 1: Open cases by severity tier")
print("=" * 60)

cursor.execute("""
    SELECT
        severity,
        COUNT(*) as case_count
    FROM cases
    WHERE status IN ('open', 'escalated')
    GROUP BY severity
    ORDER BY FIELD(severity, 'high', 'medium', 'low')
""")
for row in cursor.fetchall():
    print(f"  {row[0].upper()}: {row[1]} cases")

# ============================================================
# QUERY 2: Expert screening funnel
# JD: "T&S gates at onboarding, activation, and Golden Pool"
# ============================================================
print("\n" + "=" * 60)
print("QUERY 2: Expert screening funnel")
print("=" * 60)

cursor.execute("""
    SELECT 'Total Applied' as stage, COUNT(*) as count FROM screening_applications
    UNION ALL
    SELECT 'Approved', COUNT(*) FROM screening_applications WHERE decision = 'approved'
    UNION ALL
    SELECT 'Active Experts', COUNT(*) FROM experts WHERE status = 'active'
    UNION ALL
    SELECT 'Golden Pool', COUNT(*) FROM experts WHERE status = 'golden_pool'
""")
for row in cursor.fetchall():
    print(f"  {row[0]}: {row[1]}")

# ============================================================
# QUERY 3: Average time-to-decision for screening
# JD: "SLAs and escalation paths"
# ============================================================
print("\n" + "=" * 60)
print("QUERY 3: Average time-to-decision (screening)")
print("=" * 60)

cursor.execute("""
    SELECT
        reviewer,
        ROUND(AVG(time_to_decision_hours), 1) as avg_hours,
        COUNT(*) as applications_reviewed
    FROM screening_applications
    WHERE decision != 'pending'
    GROUP BY reviewer
    ORDER BY avg_hours
""")
for row in cursor.fetchall():
    print(f"  {row[0]}: {row[1]} hours avg ({row[2]} applications)")

# ============================================================
# QUERY 4: Case type breakdown
# JD: "identify gaming, abuse, or performance anomalies"
# ============================================================
print("\n" + "=" * 60)
print("QUERY 4: Case type breakdown")
print("=" * 60)

cursor.execute("""
    SELECT
        case_type,
        COUNT(*) as total_cases,
        SUM(CASE WHEN status = 'resolved' THEN 1 ELSE 0 END) as resolved,
        SUM(CASE WHEN status IN ('open', 'escalated') THEN 1 ELSE 0 END) as open_cases
    FROM cases
    GROUP BY case_type
    ORDER BY total_cases DESC
""")
for row in cursor.fetchall():
    print(f"  {row[0]}: {row[1]} total ({row[2]} resolved, {row[3]} open)")

# ============================================================
# QUERY 5: Enforcement actions by type
# JD: "sanctions ladder" and "consistent enforcement"
# ============================================================
print("\n" + "=" * 60)
print("QUERY 5: Enforcement actions by type")
print("=" * 60)

cursor.execute("""
    SELECT action_type, COUNT(*) as total_actions
    FROM enforcement_actions
    GROUP BY action_type
    ORDER BY total_actions DESC
""")
for row in cursor.fetchall():
    print(f"  {row[0]}: {row[1]} actions")

# ============================================================
# QUERY 6: Appeal outcomes
# JD: "appeals process" and "genuine due process"
# ============================================================
print("\n" + "=" * 60)
print("QUERY 6: Appeal outcomes")
print("=" * 60)

cursor.execute("""
    SELECT
        outcome,
        COUNT(*) as count,
        ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM appeals), 1) as percentage
    FROM appeals
    GROUP BY outcome
""")
for row in cursor.fetchall():
    print(f"  {row[0]}: {row[1]} ({row[2]}%)")

# ============================================================
# QUERY 7: Team performance
# JD: "manage a team" and "high standards for quality"
# ============================================================
print("\n" + "=" * 60)
print("QUERY 7: Team performance")
print("=" * 60)

cursor.execute("""
    SELECT name, role, cases_this_week, qa_score
    FROM team_members
    ORDER BY cases_this_week DESC
""")
for row in cursor.fetchall():
    print(f"  {row[0]} ({row[1]}): {row[2]} cases/week, QA: {row[3]}%")

# ============================================================
# QUERY 8: Experts flagged for low quality
# JD: "anomaly detection" and "investigate anomalies"
# ============================================================
print("\n" + "=" * 60)
print("QUERY 8: Experts flagged for low quality scores")
print("=" * 60)

cursor.execute("""
    SELECT expert_id, name, domain, quality_score, risk_score, status
    FROM experts
    WHERE quality_score < 0.70
        AND status IN ('active', 'golden_pool')
    ORDER BY quality_score ASC
    LIMIT 10
""")
results = cursor.fetchall()
print(f"  Top 10 lowest quality active experts:")
for row in results:
    print(f"    {row[1]} | {row[2]} | Quality: {row[3]} | Risk: {row[4]} | Status: {row[5]}")

# ============================================================
# QUERY 9: High-risk experts still active
# JD: "risk frameworks" and "risk screening"
# ============================================================
print("\n" + "=" * 60)
print("QUERY 9: High-risk experts still active on platform")
print("=" * 60)

cursor.execute("""
    SELECT
        e.expert_id, e.name, e.domain, e.country, e.quality_score,
        COUNT(c.case_id) as open_cases
    FROM experts e
    LEFT JOIN cases c ON e.expert_id = c.expert_id
        AND c.status IN ('open', 'escalated')
    WHERE e.risk_score = 'high'
        AND e.status IN ('active', 'golden_pool')
    GROUP BY e.expert_id, e.name, e.domain, e.country, e.quality_score
    ORDER BY open_cases DESC, e.quality_score ASC
    LIMIT 10
""")
results = cursor.fetchall()
print(f"  Top 10 high-risk active experts:")
for row in results:
    print(f"    {row[1]} | {row[2]} | {row[3]} | Quality: {row[4]} | Open cases: {row[5]}")

# ============================================================
# QUERY 10: Top rejection reasons
# JD: "intake workflows" and "evidence standards"
# ============================================================
print("\n" + "=" * 60)
print("QUERY 10: Top rejection reasons in screening")
print("=" * 60)

cursor.execute("""
    SELECT rejection_reason, COUNT(*) as count
    FROM screening_applications
    WHERE decision = 'rejected'
        AND rejection_reason IS NOT NULL
    GROUP BY rejection_reason
    ORDER BY count DESC
""")
for row in cursor.fetchall():
    print(f"  {row[0]}: {row[1]} rejections")

conn.close()
print("\n" + "=" * 60)
print("All queries executed successfully.")
print("=" * 60)
