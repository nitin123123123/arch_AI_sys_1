import io
import json
import re
from datetime import date, timedelta
from pathlib import Path

import pandas as pd
import streamlit as st


DATA = Path(__file__).resolve().parent / "data"
employees = pd.read_csv(DATA / "employee_profiles.csv")
catalog = pd.read_csv(DATA / "learning_catalog.csv")
schedules = pd.read_csv(DATA / "schedule_signals.csv")
rubrics = pd.read_csv(DATA / "evaluation_rubrics.csv")
quality = pd.read_csv(DATA / "quality_audit.csv")

st.set_page_config(page_title="ArchAI L&D Pipeline", layout="wide", page_icon="AI")
st.title("AI-Enabled L&D Competency, Onboarding & Career Progression System")
st.caption("Interactive prototype: ingestion, quality gates, feature store, plans, rubrics and schedule recalculation")


def quality_gate(row):
    failures = []
    if pd.isna(row["jd_version"]) or str(row["jd_version"]).strip() == "":
        failures.append("Missing JD or brief version")
    if pd.isna(row["target_skills"]) or str(row["target_skills"]).strip() == "":
        failures.append("Missing target skills")
    if str(row["pii_detected"]).lower() == "yes":
        failures.append("PII detected")
    if str(row["contradictory_feedback"]).lower() == "yes":
        failures.append("Contradictory feedback")
    if pd.isna(row["weekly_learning_hours"]) or pd.isna(row["approved_leave_days"]):
        failures.append("Missing schedule feed")
    if not failures:
        return "PASS", failures
    return "QUARANTINE", failures


def gap_features(row):
    case = row["case_type"]
    if case == "New-Hire Onboarding":
        return {
            "resume_jd_match": 60,
            "interview_improvement_severity": 55,
            "week1_responsibility_delta": 65,
            "promotion_readiness_gap": 0,
            "work_stack_delta": 0,
        }
    if case == "Internal Promotion":
        return {
            "resume_jd_match": 72,
            "interview_improvement_severity": 50,
            "week1_responsibility_delta": 0,
            "promotion_readiness_gap": 58,
            "work_stack_delta": 0,
        }
    if "PoC" in case:
        return {
            "resume_jd_match": 48,
            "interview_improvement_severity": 0,
            "week1_responsibility_delta": 0,
            "promotion_readiness_gap": 0,
            "work_stack_delta": 82,
        }
    return {k: 0 for k in ["resume_jd_match", "interview_improvement_severity",
                           "week1_responsibility_delta", "promotion_readiness_gap", "work_stack_delta"]}


def modules_for(row):
    if row["case_type"] == "New-Hire Onboarding":
        ids = ["M01", "M02", "M03"]
    elif row["case_type"] == "Internal Promotion":
        ids = ["M01", "M04"]
    elif "PoC" in row["case_type"]:
        ids = ["M01", "M02", "M05"]
    else:
        ids = []
    return catalog[catalog["module_id"].isin(ids)]


def timeline(modules, weekly_hours, start=date(2026, 12, 1), disruption_reason=""):
    cursor = start
    output = []
    for _, module in modules.iterrows():
        weeks = max(1, int((module["hours"] + weekly_hours - 1) // weekly_hours))
        end = cursor + timedelta(days=weeks * 7 - 1)
        output.append({
            "module_id": module["module_id"],
            "title": module["title"],
            "start": cursor.isoformat(),
            "end": end.isoformat(),
            "evaluation": module["evaluation_task"],
            "reviewer": module["reviewer"],
            "pass_threshold": int(module["pass_threshold"]),
            "change_reason": disruption_reason,
        })
        cursor = end + timedelta(days=1)
    return pd.DataFrame(output)


tabs = st.tabs([
    "1. CONOPS",
    "2. Data & Ingestion",
    "3. Quality Gates",
    "4. Feature Store",
    "5. Plan & Rubrics",
    "6. Schedule Engine",
    "7. Governance",
])

with tabs[0]:
    st.subheader("Concept of Operations")
    c1, c2, c3 = st.columns(3)
    c1.markdown("**New-Hire Onboarding**\nAssess formal JD, resume, interview feedback and Week-1 undocumented expectations.")
    c2.markdown("**Internal Promotion**\nAssess current vs. target role, appraisals, project history and 360 feedback.")
    c3.markdown("**Work-Stack / PoC Shift**\nAssess current stack vs. urgent target platform and delivery window.")

    st.markdown("### Personas and control posture")
    st.dataframe(pd.DataFrame([
        ["Employee", "Review gaps and availability", "Accept or challenge plan"],
        ["Manager / PoC Lead", "Confirm duties and workload", "Approve schedule and evidence"],
        ["L&D Partner", "Select content and protect equity", "Approve plan and exceptions"],
        ["SME Assessor", "Judge practical work", "Sign off rubric results"],
    ], columns=["Persona", "Responsibility", "Human approval"]), use_container_width=True)

    st.markdown("### Run modes")
    st.write("**Batch:** pre-joining preparation and promotion sweeps.")
    st.write("**On-demand:** Week-1 review, promotion nomination or PoC tagging.")
    st.write("**Event-driven:** real-time recalculation after leave, release, travel or deadline changes.")
    st.warning("Must not: auto-approve promotions, fail probation, expose restricted notes or use future outcomes as training features.")

    st.markdown("### Success metrics")
    metrics = pd.DataFrame([
        ["Plan relevance", ">=85% module acceptance"],
        ["Rubric clarity", ">=90% reviewer agreement"],
        ["Schedule latency", "<=15 minutes p95"],
        ["Skill lift", ">=20 percentage points"],
        ["Fairness parity", "<=5 percentage-point shift/leave gap"],
        ["Auditability", "100% plans traceable"],
    ], columns=["Metric", "Target"])
    st.dataframe(metrics, use_container_width=True)

with tabs[1]:
    st.subheader("Synthetic datasets")
    st.write("Upload replacement CSVs or use the included synthetic data.")
    uploaded = st.file_uploader("Upload employee_profiles.csv", type=["csv"])
    if uploaded:
        employees = pd.read_csv(uploaded)

    source_tab, learning_tab, schedule_tab, rubric_tab = st.tabs(["Employee & Role", "Learning Catalogue", "Schedules", "Evaluation Rubrics"])
    with source_tab:
        st.dataframe(employees, use_container_width=True)
    with learning_tab:
        st.dataframe(catalog, use_container_width=True)
    with schedule_tab:
        st.dataframe(schedules, use_container_width=True)
    with rubric_tab:
        st.dataframe(rubrics, use_container_width=True)

    st.markdown("### CSV downloads")
    for name in ["employee_profiles.csv", "learning_catalog.csv", "schedule_signals.csv", "evaluation_rubrics.csv", "quality_audit.csv"]:
        st.download_button(name, (DATA / name).read_text(encoding="utf-8"), file_name=name)

    st.markdown("### Storage layers")
    st.dataframe(pd.DataFrame([
        ["Bronze / Raw", "Immutable source payloads", "Receipt, checksum, source and ingestion time"],
        ["Silver", "Masked, normalised records", "Schema, quality result and processing purpose"],
        ["OLAP", "Offline snapshots and backtesting", "Point-in-time, no future outcomes"],
        ["Vector / Document", "JDs, rubrics, KT and PoC documents", "Chunk and source provenance"],
        ["OLTP", "Active plans and timelines", "Transaction, RBAC and version"],
        ["Quarantine", "Rejected records", "Reason codes and no downstream retrieval"],
    ], columns=["Layer", "Purpose", "Controls"]), use_container_width=True)

with tabs[2]:
    st.subheader("Automated validation and quarantine")
    selected_employee = st.selectbox("Select employee record", employees["employee_id"].tolist())
    row = employees[employees["employee_id"] == selected_employee].iloc[0]
    status, failures = quality_gate(row)
    if status == "PASS":
        st.success("PASS - record may enter Silver and the feature pipeline")
    else:
        st.error("QUARANTINE - record is excluded from features and plans")
        for failure in failures:
            st.write("- " + failure)

    st.markdown("### Validation results")
    audit_rows = []
    for _, employee in employees.iterrows():
        gate_status, gate_failures = quality_gate(employee)
        audit_rows.append({
            "employee_id": employee["employee_id"],
            "status": gate_status,
            "failures": "; ".join(gate_failures) if gate_failures else "Passed all gates",
        })
    st.dataframe(pd.DataFrame(audit_rows), use_container_width=True)

    with st.expander("Privacy and DPDP controls"):
        st.write("Email and Aadhaar-style PII are masked. Interview and promotion notes are restricted by RBAC.")
        st.write("Purpose limitation, minimisation, retention, correction/deletion and audit logging are required.")

with tabs[3]:
    st.subheader("Unified feature metadata")
    feature_metadata = pd.DataFrame([
        ["resume_jd_match", "Skill overlap / target role skills", "Only evidence available as of case date"],
        ["interview_improvement_severity", "Gap count and manager severity", "No future promotion or outcome fields"],
        ["week1_responsibility_delta", "Formal JD vs reconciled Week-1 notes", "Both source observations retained"],
        ["promotion_readiness_gap", "Target competency gap vs current evidence", "Excludes committee and promotion outcome"],
        ["work_stack_delta", "Target PoC skills absent from current stack", "Uses brief at tagging time"],
        ["weekly_available_learning_hours", "Calendar minus leave and high-load blocks", "Serving and offline use same key"],
    ], columns=["Feature", "Formula / source", "Leakage and skew safeguard"])
    st.dataframe(feature_metadata, use_container_width=True)

    selected_feature_employee = st.selectbox("Feature snapshot employee", employees["employee_id"].tolist(), key="features")
    feature_row = employees[employees["employee_id"] == selected_feature_employee].iloc[0]
    status, _ = quality_gate(feature_row)
    if status == "PASS":
        gap = gap_features(feature_row)
        snapshot = {
            "employee_id": selected_feature_employee,
            "feature_set_version": "fs-v1.0",
            "as_of": "2026-11-29",
            **gap,
            "weekly_available_learning_hours": float(feature_row["weekly_learning_hours"]),
            "approved_leave_days": int(feature_row["approved_leave_days"]),
            "high_load_window": bool(feature_row["high_load_window"]),
        }
        st.json(snapshot)
    else:
        st.warning("Quarantined records do not enter the feature store.")

with tabs[4]:
    st.subheader("Generated training plan and evaluation criteria")
    valid_ids = [eid for eid in employees["employee_id"] if quality_gate(employees[employees["employee_id"] == eid].iloc[0])[0] == "PASS"]
    selected_plan_employee = st.selectbox("Plan employee", valid_ids)
    plan_row = employees[employees["employee_id"] == selected_plan_employee].iloc[0]
    plan_modules = modules_for(plan_row)
    st.write("Ordered modules:")
    st.write(" -> ".join(plan_modules["module_id"] + ": " + plan_modules["title"]))
    st.dataframe(plan_modules, use_container_width=True)

    for _, module in plan_modules.iterrows():
        module_rubric = rubrics[rubrics["module_id"] == module["module_id"]]
        st.markdown(f"#### {module['module_id']} - {module['title']}")
        st.write(f"**Practical task:** {module['evaluation_task']}")
        st.write(f"**Reviewer:** {module['reviewer']} | **Pass threshold:** {module['pass_threshold']}%")
        st.dataframe(module_rubric, use_container_width=True)

with tabs[5]:
    st.subheader("Event-driven timeline recalculation")
    valid_ids = [eid for eid in employees["employee_id"] if quality_gate(employees[employees["employee_id"] == eid].iloc[0])[0] == "PASS"]
    selected_schedule_employee = st.selectbox("Timeline employee", valid_ids)
    schedule_row = employees[employees["employee_id"] == selected_schedule_employee].iloc[0]
    plan_modules = modules_for(schedule_row)
    original_hours = float(schedule_row["weekly_learning_hours"])

    disruption = st.selectbox(
        "Schedule event",
        ["None", "Release crunch", "PoC deadline shift", "Approved leave", "Quarter-end close", "Client travel"],
    )
    revised_hours = st.slider("Revised weekly learning hours", 1.0, 10.0, original_hours, 0.5)

    before = timeline(plan_modules, original_hours)
    reason = "No disruption" if disruption == "None" else f"{disruption}: bandwidth revised"
    after = timeline(plan_modules, revised_hours, disruption_reason=reason)

    c1, c2 = st.columns(2)
    with c1:
        st.markdown("### Timeline before")
        st.dataframe(before, use_container_width=True)
    with c2:
        st.markdown("### Timeline after")
        st.dataframe(after, use_container_width=True)

    diff_rows = []
    for (_, old), (_, new) in zip(before.iterrows(), after.iterrows()):
        diff_rows.append({
            "module_id": old["module_id"],
            "old_start": old["start"],
            "old_end": old["end"],
            "new_start": new["start"],
            "new_end": new["end"],
            "change_reason": reason,
            "timeline_version": "timeline-v2",
        })
    st.markdown("### Versioned timeline diff")
    st.dataframe(pd.DataFrame(diff_rows), use_container_width=True)

    st.download_button(
        "Download recalculated timeline",
        after.to_csv(index=False),
        file_name=f"{selected_schedule_employee}_timeline.csv",
        mime="text/csv",
    )

with tabs[6]:
    st.subheader("Versioning, observability and governance")
    st.json({
        "dataset_version": "ld-synthetic-2026-11-29",
        "feature_set_version": "fs-v1.0",
        "catalog_version": "catalog-v1.0",
        "rubric_version": "rubric-v1.0",
        "plan_generator_version": "plan-rules-v1.0",
        "timeline_version": "timeline-v2",
    })
    st.markdown("### Orchestration")
    st.write("Ingestion -> Quality Gates -> Feature Store -> Plan & Rubric Generation -> Schedule Event Listener")
    st.markdown("### Monitoring")
    st.dataframe(pd.DataFrame([
        ["Data drift", "Null, schema, freshness and source distribution", "Alert + quarantine"],
        ["Concept drift", "Evolving JD, promotion bar or unseen stack", "Shadow test + approval"],
        ["Schedule drift", "Recurring slippage and p95 latency", "Capacity review"],
        ["Fairness", "Shift and approved-leave plan acceptance gaps", "Human review and rule adjustment"],
        ["Auditability", "Missing source/feature/rule/rubric lineage", "Block publication"],
    ], columns=["Monitor", "Signal", "Action"]), use_container_width=True)

    st.markdown("### RBAC summary")
    st.write("Employee: own plan and availability. Manager: team workload and practical evidence. L&D: governed catalogue and plan approval. SME: rubric evidence and sign-off. Promotion committee: restricted promotion signals.")
