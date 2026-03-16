# Trust \& Safety Operations Dashboard

A production-style operational dashboard for a Trust \& Safety function at an expert marketplace platform. Built with SQL (MySQL), Python (Streamlit + Plotly) to demonstrate the ability to independently query data, build live dashboards, and investigate anomalies without waiting on a data team.

## Dashboard Preview

[View the full interactive dashboard preview (PDF)](T%26S%20Operations%20Dashboard%20Interactive%20Dashboard.pdf)

## What This Is

This project simulates the operational metrics a Trust \& Safety Manager would monitor daily at an AI data labeling platform, where expert data labelers are vetted, activated, monitored, and held accountable for platform integrity.

The live dashboard connects directly to a MySQL database and displays:

* **Case severity triage** — open investigations by risk tier (high/medium/low)
* **Expert screening funnel** — applicant pipeline from applied → approved → active → Golden Pool
* **Case type breakdown** — credential fraud, quality manipulation, multi-accounting, behavioral flags, payment fraud, data leakage
* **Enforcement actions** — warnings, suspensions, and removals (sanctions ladder)
* **Team performance** — cases per specialist and QA scores
* **Screening rejection reasons** — why applicants are being rejected
* **Appeal outcomes** — enforcement decisions upheld vs overturned
* **Anomaly flags** — low-quality and high-risk experts still active
* **Flagged experts table** — searchable list of experts requiring review

## Architecture

```
MySQL Database (ts\_operations)
        |
        | SQL queries
        v
Python (Streamlit + Plotly)
        |
        | Live web app
        v
Browser (interactive dashboard)
```

## How It Works

1. **`setup\_database.py`** — Creates a MySQL database with mock T\&S data: 200 experts, 200 screening applications, 150 investigation cases, 38 enforcement actions, 17 appeals, and 4 team members.
2. **`ts\_queries.py`** — 10 SQL queries that pull operational metrics. Each query maps to a T\&S responsibility (severity triage, screening funnel, anomaly detection, enforcement trends, appeal outcomes, team performance). Run standalone to see raw results.
3. **`dashboard\_app.py`** — Streamlit application that connects to MySQL, runs SQL queries in real time, and renders an interactive dashboard with Plotly charts. This is the live dashboard.

## Quick Start

### Prerequisites

* Python 3.8+
* MySQL installed and running

### Setup

```bash
# Install Python dependencies
pip install plotly streamlit mysql-connector-python pandas

# Update MySQL credentials in all three .py files
# Change MYSQL\_PASSWORD = 'YOUR\_PASSWORD\_HERE' to your actual password

# Create the database and populate with mock data
python setup\_database.py

# (Optional) Run SQL queries in terminal to see raw results
python ts\_queries.py

# Launch the live dashboard
streamlit run dashboard\_app.py
```

The dashboard opens in your browser at `http://localhost:8501`

## SQL Queries Included

|Query|Purpose|T\&S Responsibility|
|-|-|-|
|Open cases by severity|Triage workload|Risk severity tiers|
|Expert screening funnel|Monitor onboarding pipeline|T\&S gates at onboarding|
|Time-to-decision|Track screening SLA|SLAs and escalation paths|
|Case type breakdown|Identify threat trends|Gaming, abuse, anomalies|
|Enforcement actions|Monitor sanctions ladder|Consistent enforcement|
|Appeal outcomes|Evaluate enforcement fairness|Appeals and due process|
|Team performance|Manage specialist workload|Team leadership|
|Low quality experts|Flag anomalies|Anomaly detection|
|High-risk active experts|Escalated review|Risk frameworks|
|Rejection reasons|Improve screening controls|Intake workflows|

## Tech Stack

* **Database**: MySQL
* **Language**: Python, SQL
* **Dashboard**: Streamlit + Plotly
* **Data Processing**: pandas

## Context

This project was built as a portfolio demonstration of T\&S operational analytics for expert marketplace platforms. All data is mock/synthetic, no real platform data is used.

## Author

Kerrington Harvey, CFE
[LinkedIn](https://linkedin.com/in/kerringtonharvey) | [GitHub](https://github.com/Kerrington-Harvey)

