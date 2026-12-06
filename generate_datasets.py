import json
from pathlib import Path
import pandas as pd


ROOT = Path(__file__).resolve().parent
DATA = ROOT / "Streamlit_App" / "data"
DATA.mkdir(parents=True, exist_ok=True)

employees = [
    {
        "employee_id": "EMP-1001",
        "case_type": "New-Hire Onboarding",
        "current_role": "New Joiner",
        "target_role": "Junior Platform Engineer",
        "current_stack": "Python, REST APIs, SQL",
        "target_skills": "Python, REST APIs, SQL, Git, Linux, Kubernetes, Observability",
        "resume_or_work_history": "MCA graduate; 2 years Python, REST APIs, SQL and customer support automation",
        "feedback": "Interview positives: clear communicator, strong debugging. Gaps: limited Kubernetes and no production observability.",
        "week1_or_assignment_notes": "Team uses legacy Jenkins handoffs; manual certificate renewal; Thursday platform lead review.",
        "jd_version": "JD-2026-04",
        "deadline": "",
        "weekly_learning_hours": 6,
        "approved_leave_days": 0,
        "high_load_window": "Fortnightly production release",
        "pii_detected": "No",
        "contradictory_feedback": "No",
    },
    {
        "employee_id": "EMP-2045",
        "case_type": "Internal Promotion",
        "current_role": "Senior Analyst",
        "target_role": "Analytics Manager",
        "current_stack": "SQL, Power BI, Stakeholder management",
        "target_skills": "People leadership, Architecture, SQL, Executive communication, Cloud analytics",
        "resume_or_work_history": "5 years analytics, stakeholder reporting and SQL; led three BI migrations",
        "feedback": "Appraisal: exceeds ownership expectations; needs technical leadership. 360: trusted lead; needs stronger delegation and executive communication.",
        "week1_or_assignment_notes": "Target role requires architecture judgement and team coaching.",
        "jd_version": "JD-2026-08",
        "deadline": "",
        "weekly_learning_hours": 4,
        "approved_leave_days": 1,
        "high_load_window": "Quarter-end close and team planning",
        "pii_detected": "No",
        "contradictory_feedback": "No",
    },
    {
        "employee_id": "EMP-3098",
        "case_type": "Work-Stack / Assignment / PoC",
        "current_role": "Java Application Engineer",
        "target_role": "Cloud PoC Delivery Engineer",
        "current_stack": "Java, Oracle, REST APIs",
        "target_skills": "Azure Functions, Event Hub, Key Vault, Application Insights",
        "resume_or_work_history": "Java REST service delivery and Oracle integration experience",
        "feedback": "PoC manager requires secure delivery and operations demonstration.",
        "week1_or_assignment_notes": "Within 14 days, build secure Azure Functions API with Event Hub, Key Vault and Application Insights.",
        "jd_version": "POC-BRIEF-2026-11",
        "deadline": "2026-12-13",
        "weekly_learning_hours": 6,
        "approved_leave_days": 0,
        "high_load_window": "PoC demo and deadline",
        "pii_detected": "No",
        "contradictory_feedback": "No",
    },
    {
        "employee_id": "EMP-BAD",
        "case_type": "Malformed / Incomplete",
        "current_role": "Unknown",
        "target_role": "Platform Engineer",
        "current_stack": "Unknown",
        "target_skills": "",
        "resume_or_work_history": "Candidate notes and email joe.sample@example.com",
        "feedback": "Interview positives: good. Gaps: poor. Contradictory field present.",
        "week1_or_assignment_notes": "",
        "jd_version": "",
        "deadline": "",
        "weekly_learning_hours": None,
        "approved_leave_days": None,
        "high_load_window": "",
        "pii_detected": "Yes",
        "contradictory_feedback": "Yes",
    },
]

learning_catalog = [
    ["M01", "Python and API Foundations", "Python;REST APIs", "", 2, "Submit one tested REST API with authentication and a 10-minute demo.", "Engineering SME", 80],
    ["M02", "Git, Linux and Team Delivery", "Git;Linux", "M01", 2, "Complete a branch/release exercise and obtain SME sign-off.", "Reporting Manager", 80],
    ["M03", "Cloud, Kubernetes and Observability", "Kubernetes;Observability;Azure Functions", "M01|M02", 4, "Deploy a monitored service and defend an incident runbook.", "Platform SME", 80],
    ["M04", "Analytics Architecture and Executive Communication", "Architecture;Executive communication;People leadership;Cloud analytics", "M01", 4, "Present an architecture recommendation and leadership 30-60-90 plan.", "Promotion Committee Member", 85],
    ["M05", "Azure Event-Driven Integration", "Azure Functions;Event Hub;Key Vault;Application Insights", "M01|M02", 6, "Deliver a secure PoC, operations runbook and deadline demo.", "PoC Manager", 85],
]
pd.DataFrame(learning_catalog, columns=[
    "module_id", "title", "skills", "prerequisites", "hours", "evaluation_task",
    "reviewer", "pass_threshold"
]).to_csv(DATA / "learning_catalog.csv", index=False)

schedule_signals = [
    ["EMP-1001", "2026-11-29", "calendar", "Fortnightly production release", 6, 0, "NORMAL"],
    ["EMP-1001", "2026-12-08", "leave_or_shift", "Release crunch reducing study bandwidth to 1.5 h/week", 1.5, 0, "DISRUPTION"],
    ["EMP-2045", "2026-11-29", "calendar", "Quarter-end close and team planning", 4, 1, "NORMAL"],
    ["EMP-3098", "2026-11-29", "poc_event", "PoC deadline 2026-12-13", 6, 0, "NORMAL"],
    ["EMP-BAD", "", "missing_feed", "", None, None, "QUARANTINE"],
]
pd.DataFrame(schedule_signals, columns=[
    "employee_id", "event_date", "event_type", "description",
    "weekly_learning_hours", "approved_leave_days", "status"
]).to_csv(DATA / "schedule_signals.csv", index=False)

rubrics = [
    ["M01", "Technical correctness", 40, "Demonstrate a working API"],
    ["M01", "Testing", 30, "Include passing unit and integration tests"],
    ["M01", "Security", 30, "Apply authentication and input validation"],
    ["M02", "Workflow correctness", 40, "Complete branch and release workflow"],
    ["M02", "Documentation", 30, "Document handoff and run steps"],
    ["M02", "Team handoff", 30, "Obtain reviewer sign-off"],
    ["M03", "Deployment", 35, "Deploy successfully"],
    ["M03", "Monitoring", 35, "Create useful health and error signals"],
    ["M03", "Runbook", 30, "Document incident response"],
    ["M04", "Architecture", 35, "Recommend a defensible architecture"],
    ["M04", "Leadership", 35, "Define a 30-60-90 leadership plan"],
    ["M04", "Communication", 30, "Present clearly to executives"],
    ["M05", "Delivery", 40, "Meet PoC function and deadline"],
    ["M05", "Security", 25, "Protect secrets and access"],
    ["M05", "Observability", 20, "Enable logs, metrics and traces"],
    ["M05", "Operations", 15, "Provide operational handoff"],
]
pd.DataFrame(rubrics, columns=[
    "module_id", "criterion", "weight", "evidence"
]).to_csv(DATA / "evaluation_rubrics.csv", index=False)

pd.DataFrame(employees).to_csv(DATA / "employee_profiles.csv", index=False)

quality_audit = [
    ["EMP-1001", "PASS", "", "2026-11-29T19:40:01Z"],
    ["EMP-2045", "PASS", "", "2026-11-29T19:40:01Z"],
    ["EMP-3098", "PASS", "", "2026-11-29T19:40:02Z"],
    ["EMP-BAD", "QUARANTINE", "missing JD version and required skills; exposed PII; contradictory feedback; missing schedule feed", "2026-11-29T19:40:02Z"],
]
pd.DataFrame(quality_audit, columns=[
    "employee_id", "quality_status", "failure_reasons", "processed_at"
]).to_csv(DATA / "quality_audit.csv", index=False)

print(DATA)
