"""
Trust & Safety Operations Dashboard — Database Setup (MySQL)
=============================================================
This script creates a MySQL database with mock data representing
a T&S function at an expert marketplace platform.

Prerequisites:
- MySQL installed and running
- MySQL root password known

Tables:
- experts: The data labelers on the platform
- screening_applications: Onboarding applications and outcomes
- cases: T&S investigations
- enforcement_actions: Warnings, suspensions, removals
- appeals: Experts appealing enforcement decisions
- team_members: T&S specialists who handle cases
"""

import mysql.connector
import random
from datetime import datetime, timedelta

# ============================================================
# UPDATE THESE WITH YOUR MYSQL CREDENTIALS
# ============================================================
MYSQL_HOST = 'localhost'
MYSQL_USER = 'root'
MYSQL_PASSWORD = 'YOUR_PASSWORD_HERE'  
DATABASE_NAME = 'ts_operations'

# Connect to MySQL server (no database selected yet)
conn = mysql.connector.connect(
    host=MYSQL_HOST,
    user=MYSQL_USER,
    password=MYSQL_PASSWORD
)
cursor = conn.cursor()

# Create database
cursor.execute(f"DROP DATABASE IF EXISTS {DATABASE_NAME}")
cursor.execute(f"CREATE DATABASE {DATABASE_NAME}")
cursor.execute(f"USE {DATABASE_NAME}")

print(f"Database '{DATABASE_NAME}' created.")

# ============================================================
# CREATE TABLES
# ============================================================

# TABLE 1: experts
# The data labelers on the platform.
# Status tracks their lifecycle: applied > active > golden_pool
# or suspended > offboarded
cursor.execute('''
CREATE TABLE experts (
    expert_id INT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100) NOT NULL,
    domain VARCHAR(50) NOT NULL,
    country VARCHAR(50) NOT NULL,
    status VARCHAR(20) NOT NULL,
    risk_score VARCHAR(10) NOT NULL,
    applied_date DATE NOT NULL,
    activated_date DATE,
    quality_score DECIMAL(4,2)
)
''')

# TABLE 2: screening_applications
# Every expert goes through screening before activation.
# Tracks the onboarding funnel.
cursor.execute('''
CREATE TABLE screening_applications (
    application_id INT PRIMARY KEY,
    expert_id INT,
    applied_date DATE NOT NULL,
    decision VARCHAR(20) NOT NULL,
    decision_date DATE NOT NULL,
    rejection_reason VARCHAR(100),
    reviewer VARCHAR(50) NOT NULL,
    time_to_decision_hours DECIMAL(5,1),
    FOREIGN KEY (expert_id) REFERENCES experts(expert_id)
)
''')

# TABLE 3: cases
# T&S investigations — credential fraud, quality manipulation,
# multi-accounting, behavioral flags, payment fraud, data leakage.
cursor.execute('''
CREATE TABLE cases (
    case_id INT PRIMARY KEY,
    expert_id INT,
    case_type VARCHAR(30) NOT NULL,
    severity VARCHAR(10) NOT NULL,
    status VARCHAR(20) NOT NULL,
    opened_date DATE NOT NULL,
    closed_date DATE,
    assigned_to VARCHAR(50) NOT NULL,
    resolution VARCHAR(30),
    decision_rationale VARCHAR(200),
    FOREIGN KEY (expert_id) REFERENCES experts(expert_id)
)
''')

# TABLE 4: enforcement_actions
# Actions taken against experts — warnings, suspensions, removals.
# This is the sanctions ladder.
cursor.execute('''
CREATE TABLE enforcement_actions (
    action_id INT PRIMARY KEY,
    case_id INT,
    expert_id INT,
    action_type VARCHAR(20) NOT NULL,
    action_date DATE NOT NULL,
    reason VARCHAR(100) NOT NULL,
    FOREIGN KEY (case_id) REFERENCES cases(case_id),
    FOREIGN KEY (expert_id) REFERENCES experts(expert_id)
)
''')

# TABLE 5: appeals
# Experts can appeal enforcement decisions.
# Tracking outcomes tells you if enforcement is fair.
cursor.execute('''
CREATE TABLE appeals (
    appeal_id INT PRIMARY KEY,
    enforcement_action_id INT,
    expert_id INT,
    filed_date DATE NOT NULL,
    outcome VARCHAR(20) NOT NULL,
    reviewed_by VARCHAR(50) NOT NULL,
    review_date DATE NOT NULL,
    rationale VARCHAR(200),
    FOREIGN KEY (enforcement_action_id) REFERENCES enforcement_actions(action_id),
    FOREIGN KEY (expert_id) REFERENCES experts(expert_id)
)
''')

# TABLE 6: team_members
# The T&S specialists who handle screening and investigations.
cursor.execute('''
CREATE TABLE team_members (
    member_id INT PRIMARY KEY,
    name VARCHAR(50) NOT NULL,
    role VARCHAR(50) NOT NULL,
    cases_this_week INT DEFAULT 0,
    qa_score DECIMAL(4,1) DEFAULT 0.0
)
''')

print("Tables created.")

# ============================================================
# GENERATE MOCK DATA
# ============================================================

random.seed(42)

domains = ['Legal', 'Medical', 'Engineering', 'Data Science', 'Finance',
           'Academic Research', 'Software Development', 'Linguistics']

countries = ['United States', 'Kenya', 'India', 'United Kingdom', 'Philippines',
             'Nigeria', 'Canada', 'Germany', 'Brazil', 'Australia']

statuses = ['active', 'active', 'active', 'active', 'golden_pool',
            'suspended', 'offboarded', 'applied']

risk_levels = ['low', 'low', 'low', 'medium', 'medium', 'high']

# Generate 200 experts
experts = []
for i in range(1, 201):
    domain = random.choice(domains)
    country = random.choice(countries)
    status = random.choice(statuses)
    risk = random.choice(risk_levels)
    applied = datetime(2025, 6, 1) + timedelta(days=random.randint(0, 270))
    activated = applied + timedelta(days=random.randint(1, 7)) if status != 'applied' else None
    quality = round(random.uniform(0.55, 0.99), 2) if status not in ['applied', 'offboarded'] else None

    experts.append((
        i, f'Expert_{i:03d}', f'expert{i}@email.com', domain, country,
        status, risk, applied.date(),
        activated.date() if activated else None,
        quality
    ))

cursor.executemany('''
    INSERT INTO experts VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
''', experts)

# Generate screening applications
applications = []
reviewers = ['Specialist_A', 'Specialist_B', 'Specialist_C', 'Specialist_D']
rejection_reasons = ['Credential mismatch', 'Incomplete documentation',
                     'Failed identity verification', 'Duplicate account detected',
                     'Insufficient domain expertise']

for i, exp in enumerate(experts, 1):
    expert_id = exp[0]
    applied_date = exp[7]
    status = exp[5]

    if status == 'applied':
        decision = 'pending'
        decision_date = applied_date
        reason = None
    elif status == 'offboarded':
        decision = random.choice(['approved', 'rejected'])
        decision_date = applied_date + timedelta(days=random.randint(1, 5))
        reason = random.choice(rejection_reasons) if decision == 'rejected' else None
    else:
        approved = random.random() > 0.18
        decision = 'approved' if approved else 'rejected'
        decision_date = applied_date + timedelta(days=random.randint(1, 5))
        reason = random.choice(rejection_reasons) if not approved else None

    ttd = round(random.uniform(8, 96), 1)

    applications.append((
        i, expert_id, applied_date, decision, decision_date,
        reason, random.choice(reviewers), ttd
    ))

cursor.executemany('''
    INSERT INTO screening_applications VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
''', applications)

# Generate T&S cases
case_types = ['credential_fraud', 'quality_manipulation', 'multi_accounting',
              'behavioral_flag', 'payment_fraud', 'data_leakage']
severities = ['high', 'medium', 'low']
case_statuses = ['open', 'open', 'resolved', 'resolved', 'resolved', 'escalated']
resolutions = ['no_violation', 'warning_issued', 'suspended', 'removed', 'monitoring']

cases = []
for i in range(1, 151):
    expert_id = random.randint(1, 200)
    case_type = random.choice(case_types)
    severity = 'high' if case_type in ['credential_fraud', 'data_leakage'] else random.choice(severities)
    status = random.choice(case_statuses)
    opened = datetime(2026, 1, 1) + timedelta(days=random.randint(0, 72))
    closed = opened + timedelta(days=random.randint(1, 5)) if status == 'resolved' else None
    resolution = random.choice(resolutions) if status == 'resolved' else None

    cases.append((
        i, expert_id, case_type, severity, status,
        opened.date(),
        closed.date() if closed else None,
        random.choice(reviewers), resolution,
        f'Decision rationale for case {i}' if resolution else None
    ))

cursor.executemany('''
    INSERT INTO cases VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
''', cases)

# Generate enforcement actions
actions = []
action_id = 1
for case in cases:
    if case[8] in ['warning_issued', 'suspended', 'removed']:
        action_type = case[8].replace('_issued', '')
        if action_type == 'warning_issued':
            action_type = 'warning'
        actions.append((
            action_id, case[0], case[1], action_type,
            case[6], case[8]
        ))
        action_id += 1

cursor.executemany('''
    INSERT INTO enforcement_actions VALUES (%s, %s, %s, %s, %s, %s)
''', actions)

# Generate appeals
appeals = []
appeal_id = 1
for action in actions:
    if random.random() < 0.25:
        filed = action[4] + timedelta(days=random.randint(1, 3))
        upheld = random.random() > 0.12
        outcome = 'upheld' if upheld else 'overturned'
        review_date = filed + timedelta(days=random.randint(1, 4))
        appeals.append((
            appeal_id, action[0], action[2],
            filed, outcome,
            'T&S Manager', review_date,
            f'Appeal review rationale for appeal {appeal_id}'
        ))
        appeal_id += 1

cursor.executemany('''
    INSERT INTO appeals VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
''', appeals)

# Generate team members
team = [
    (1, 'Specialist_A', 'Risk Screening Specialist', 34, 94.2),
    (2, 'Specialist_B', 'Risk Screening Specialist', 29, 91.8),
    (3, 'Specialist_C', 'Investigation Specialist', 22, 96.1),
    (4, 'Specialist_D', 'Investigation Specialist', 18, 93.5),
]

cursor.executemany('''
    INSERT INTO team_members VALUES (%s, %s, %s, %s, %s)
''', team)

conn.commit()
conn.close()

print(f"\nDatabase setup complete:")
print(f"  - {len(experts)} experts")
print(f"  - {len(applications)} screening applications")
print(f"  - {len(cases)} cases")
print(f"  - {len(actions)} enforcement actions")
print(f"  - {len(appeals)} appeals")
print(f"  - {len(team)} team members")
print(f"\nYou can now view the tables in MySQL Workbench.")
