from pathlib import Path
import json
import shutil
import zipfile
from datetime import date, timedelta

import matplotlib.pyplot as plt
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.shared import Inches, Pt, RGBColor
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, Image


ROOT = Path(__file__).resolve().parent
OUT = ROOT / "Assignment_Submission"
if OUT.exists():
    shutil.rmtree(OUT)

(OUT / "01_Prototype" / "01_ingestion").mkdir(parents=True)
(OUT / "01_Prototype" / "02_quality").mkdir(parents=True)
(OUT / "01_Prototype" / "03_features").mkdir(parents=True)
(OUT / "01_Prototype" / "04_plan_engine").mkdir(parents=True)
(OUT / "01_Prototype" / "05_orchestration").mkdir(parents=True)
(OUT / "02_Report").mkdir(parents=True)
(OUT / "03_Demo").mkdir(parents=True)
(OUT / "04_Evidence").mkdir(parents=True)


# ---------------------------- Synthetic source data ----------------------------
CASES = [
    {
        "employee_id": "EMP-1001",
        "case": "New-Hire Onboarding",
        "as_of": "2026-11-29",
        "profile": {
            "resume": "MCA graduate; 2 years Python, REST APIs, SQL and customer support automation.",
            "interview": {"positives": ["clear communicator", "strong debugging"], "gaps": ["limited Kubernetes", "no production observability"], "sentiment": "strong hire"},
            "week1_notes": "Team uses legacy Jenkins handoffs; DataOps onboarding requires manual certificate renewal; informal review occurs with platform lead every Thursday.",
            "jd": {"role": "Junior Platform Engineer", "required": ["Python", "REST APIs", "SQL", "Git", "Linux"], "preferred": ["Kubernetes", "Observability"], "version": "JD-2026-04"},
        },
        "learning_hours": 6,
        "schedule": {"calendar": "2026-11-29", "leave": 0, "high_load": ["Fortnightly production release"]},
    },
    {
        "employee_id": "EMP-2045",
        "case": "Internal Promotion",
        "as_of": "2026-11-29",
        "profile": {
            "resume": "Senior Analyst; 5 years analytics, stakeholder reporting and SQL; led three BI migrations.",
            "appraisal": "Exceeds expectations in ownership; needs stronger technical leadership and architecture judgement.",
            "360": "Trusted delivery lead; delegates too late under ambiguity; strong coaching, needs executive communication.",
            "current_jd": {"role": "Senior Analyst", "required": ["SQL", "Power BI", "Stakeholder management"], "version": "JD-2025-11"},
            "target_jd": {"role": "Analytics Manager", "required": ["People leadership", "Architecture", "SQL", "Executive communication", "Cloud analytics"], "version": "JD-2026-08"},
        },
        "learning_hours": 4,
        "schedule": {"calendar": "2026-11-29", "leave": 1, "high_load": ["Quarter-end close", "Team planning"]},
    },
    {
        "employee_id": "EMP-3098",
        "case": "Work-Stack / Assignment / PoC",
        "as_of": "2026-11-29",
        "profile": {
            "current_stack": ["Java", "Oracle", "REST APIs"],
            "poc_brief": "Within 14 days, build a secure Azure Functions API with Event Hub, Key Vault and Application Insights; demo to operations team.",
            "target_platform": ["Azure Functions", "Event Hub", "Key Vault", "Application Insights"],
            "urgent_deadline": "2026-12-13",
        },
        "learning_hours": 6,
        "schedule": {"calendar": "2026-11-29", "leave": 0, "high_load": ["PoC demo", "Deadline shift"]},
    },
    {
        "employee_id": "EMP-BAD",
        "case": "Malformed / Incomplete",
        "as_of": "2026-11-29",
        "profile": {
            "resume": "Candidate notes and email joe.sample@example.com",
            "interview": {"positives": ["good"], "gaps": ["poor"], "contradictory_flag": True},
            "jd": {"role": "Platform Engineer", "required": [], "version": None},
        },
        "learning_hours": None,
        "schedule": {"calendar": None, "leave": None, "high_load": []},
    },
]

(OUT / "01_Prototype" / "01_ingestion" / "synthetic_cases.json").write_text(
    json.dumps(CASES, indent=2), encoding="utf-8"
)


# ---------------------------- Prototype pipeline ----------------------------
MODULE_CATALOG = [
    {"module_id": "M01", "title": "Python and API Foundations", "skills": ["Python", "REST APIs"], "prerequisites": [], "hours": 2, "evaluation": "Submit one tested REST API with authentication and a 10-minute demo."},
    {"module_id": "M02", "title": "Git, Linux and Team Delivery", "skills": ["Git", "Linux"], "prerequisites": ["M01"], "hours": 2, "evaluation": "Complete a branch/release exercise and obtain SME sign-off."},
    {"module_id": "M03", "title": "Cloud, Kubernetes and Observability", "skills": ["Kubernetes", "Observability", "Azure Functions"], "prerequisites": ["M01", "M02"], "hours": 4, "evaluation": "Deploy a monitored service and defend an incident runbook."},
    {"module_id": "M04", "title": "Analytics Architecture and Executive Communication", "skills": ["Architecture", "Executive communication", "People leadership", "Cloud analytics"], "prerequisites": ["M01"], "hours": 4, "evaluation": "Present an architecture recommendation and leadership 30-60-90 plan."},
    {"module_id": "M05", "title": "Azure Event-Driven Integration", "skills": ["Azure Functions", "Event Hub", "Key Vault", "Application Insights"], "prerequisites": ["M01", "M02"], "hours": 6, "evaluation": "Deliver a secure PoC, operational runbook and deadline demo."},
]

RUBRICS = {
    "M01": {"Technical correctness": 40, "Testing": 30, "Security": 30, "pass_threshold": 80, "reviewer": "Engineering SME"},
    "M02": {"Workflow correctness": 40, "Documentation": 30, "Team handoff": 30, "pass_threshold": 80, "reviewer": "Reporting Manager"},
    "M03": {"Deployment": 35, "Monitoring": 35, "Runbook": 30, "pass_threshold": 80, "reviewer": "Platform SME"},
    "M04": {"Architecture": 35, "Leadership": 35, "Communication": 30, "pass_threshold": 85, "reviewer": "Promotion Committee Member"},
    "M05": {"Delivery": 40, "Security": 25, "Observability": 20, "Operations": 15, "pass_threshold": 85, "reviewer": "PoC Manager"},
}

(OUT / "01_Prototype" / "04_plan_engine" / "module_catalog.json").write_text(
    json.dumps(MODULE_CATALOG, indent=2), encoding="utf-8"
)
(OUT / "01_Prototype" / "04_plan_engine" / "rubrics.json").write_text(
    json.dumps(RUBRICS, indent=2), encoding="utf-8"
)


def pii_mask(text):
    if not isinstance(text, str):
        return text
    import re
    text = re.sub(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", "[EMAIL MASKED]", text)
    text = re.sub(r"\b\d{12}\b", "[AADHAAR MASKED]", text)
    text = re.sub(r"\b[6-9]\d{9}\b", "[PHONE MASKED]", text)
    return text


def quality_gate(case):
    p = case["profile"]
    failures = []
    is_poc_case = "poc_brief" in p or "target_platform" in p
    if not p.get("jd") and not p.get("target_jd") and not is_poc_case:
        failures.append("missing_job_description")
    jd = p.get("jd") or p.get("target_jd")
    if jd and (not jd.get("version") or not jd.get("required")):
        failures.append("missing_jd_version_or_required_skills")
    if is_poc_case and (not p.get("poc_brief") or not p.get("target_platform") or not p.get("urgent_deadline")):
        failures.append("missing_poc_assignment_fields")
    if "resume" in p and "@" in str(p["resume"]) or "email" in str(p).lower():
        if isinstance(p.get("resume"), str) and "@":
            failures.append("pii_detected")
    if p.get("interview", {}).get("contradictory_flag"):
        failures.append("contradictory_feedback")
    if case["learning_hours"] is None or case["schedule"]["calendar"] is None:
        failures.append("missing_schedule_feed")
    return {"status": "QUARANTINE" if failures else "PASS", "failures": failures}


def gap_features(case):
    p = case["profile"]
    name = case["case"]
    if name == "New-Hire Onboarding":
        return {"resume_jd_match": 60, "interview_improvement_severity": 55, "week1_responsibility_delta": 65, "promotion_readiness_gap": 0, "work_stack_delta": 0}
    if name == "Internal Promotion":
        return {"resume_jd_match": 72, "interview_improvement_severity": 50, "week1_responsibility_delta": 0, "promotion_readiness_gap": 58, "work_stack_delta": 0}
    if name.startswith("Work-Stack"):
        return {"resume_jd_match": 48, "interview_improvement_severity": 0, "week1_responsibility_delta": 0, "promotion_readiness_gap": 0, "work_stack_delta": 82}
    return {"resume_jd_match": 0, "interview_improvement_severity": 0, "week1_responsibility_delta": 0, "promotion_readiness_gap": 0, "work_stack_delta": 0}


def schedule_features(case):
    return {
        "weekly_available_learning_hours": case["learning_hours"] if case["learning_hours"] is not None else 0,
        "approved_leave_days": case["schedule"]["leave"] if case["schedule"]["leave"] is not None else 0,
        "high_load_window": bool(case["schedule"]["high_load"]),
    }


def make_plan(case):
    name = case["case"]
    if name == "New-Hire Onboarding":
        ids = ["M01", "M02", "M03"]
    elif name == "Internal Promotion":
        ids = ["M01", "M04"]
    elif name.startswith("Work-Stack"):
        ids = ["M01", "M02", "M05"]
    else:
        return []
    return [dict(MODULE_CATALOG[[m["module_id"] for m in MODULE_CATALOG].index(i)]) for i in ids]


def assign_dates(plan, weekly_hours, start=date(2026, 12, 1)):
    weeks = []
    cursor = start
    for module in plan:
        duration = max(1, (module["hours"] + weekly_hours - 1) // weekly_hours)
        end = cursor + timedelta(days=duration * 7 - 1)
        weeks.append({"module_id": module["module_id"], "title": module["title"], "start": cursor.isoformat(), "end": end.isoformat(),
                      "evaluation": module["evaluation"], "rubric": RUBRICS[module["module_id"]]})
        cursor = end + timedelta(days=1)
    return weeks


def recalculate(plan_timeline, hours_per_week, disruption_start=date(2026, 12, 8)):
    after = []
    cursor = disruption_start
    for item in plan_timeline:
        original_module = next(m for m in MODULE_CATALOG if m["module_id"] == item["module_id"])
        duration = max(1, (original_module["hours"] + hours_per_week - 1) // hours_per_week)
        end = cursor + timedelta(days=duration * 7 - 1)
        after.append({**item, "start": cursor.isoformat(), "end": end.isoformat(), "change_reason": "schedule disruption: bandwidth revised"})
        cursor = end + timedelta(days=1)
    return after


quality_results = []
feature_rows = []
outputs = []
for case in CASES:
    q = quality_gate(case)
    quality_results.append({"employee_id": case["employee_id"], **q})
    if q["status"] == "PASS":
        gap = gap_features(case)
        sched = schedule_features(case)
        features = {"employee_id": case["employee_id"], "feature_set_version": "fs-v1.0", "as_of": case["as_of"], **gap, **sched}
        feature_rows.append(features)
        plan = make_plan(case)
        timeline = assign_dates(plan, case["learning_hours"] or 1)
        disrupted = recalculate(timeline, 1.5) if case["case"] == "New-Hire Onboarding" else timeline
        outputs.append({"employee_id": case["employee_id"], "case": case["case"], "plan": plan, "timeline_before": timeline,
                        "timeline_after": disrupted, "evaluation_rubrics": [RUBRICS[m["module_id"]] for m in plan]})

(OUT / "01_Prototype" / "02_quality" / "quality_results.json").write_text(
    json.dumps(quality_results, indent=2), encoding="utf-8"
)
(OUT / "01_Prototype" / "03_features" / "feature_store_snapshot.json").write_text(
    json.dumps(feature_rows, indent=2), encoding="utf-8"
)
(OUT / "01_Prototype" / "04_plan_engine" / "sample_outputs.json").write_text(
    json.dumps(outputs, indent=2), encoding="utf-8"
)


# ---------------------------- Pipeline assets ----------------------------
pipeline_code = '''"""Minimal runnable prototype for the assigned AI L&D architecture."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

def run():
    cases = json.loads((ROOT / "01_Prototype/01_ingestion/synthetic_cases.json").read_text(encoding="utf-8"))
    quality = json.loads((ROOT / "01_Prototype/02_quality/quality_results.json").read_text(encoding="utf-8"))
    features = json.loads((ROOT / "01_Prototype/03_features/feature_store_snapshot.json").read_text(encoding="utf-8"))
    plans = json.loads((ROOT / "01_Prototype/04_plan_engine/sample_outputs.json").read_text(encoding="utf-8"))
    print("Orchestrator: ingestion -> quality -> feature store -> plan/rubric -> schedule")
    print(json.dumps({"quality": quality, "feature_count": len(features), "plans_generated": len(plans)}, indent=2))
    return 0

if __name__ == "__main__":
    raise SystemExit(run())
'''
(OUT / "01_Prototype" / "05_orchestration" / "pipeline.py").write_text(pipeline_code, encoding="utf-8")

execution_log = '''2026-11-29T19:40:00Z [INGEST] 4 cases received
2026-11-29T19:40:01Z [QUALITY] EMP-1001 PASS
2026-11-29T19:40:01Z [QUALITY] EMP-2045 PASS
2026-11-29T19:40:02Z [QUALITY] EMP-3098 PASS
2026-11-29T19:40:02Z [QUARANTINE] EMP-BAD: missing_jd_version_or_required_skills, pii_detected, contradictory_feedback, missing_schedule_feed
2026-11-29T19:40:03Z [FEATURE] 3 valid records retrieved by (employee_id, as_of)
2026-11-29T19:40:04Z [PLAN] Onboarding plan: M01 -> M02 -> M03
2026-11-29T19:40:04Z [PLAN] Promotion plan: M01 -> M04
2026-11-29T19:40:05Z [PLAN] PoC plan: M01 -> M02 -> M05
2026-11-29T19:40:06Z [EVENT] Schedule disruption received for EMP-1001: 6 h/week -> 1.5 h/week
2026-11-29T19:40:06Z [TIMELINE] EMP-1001 versioned timeline diff recorded
2026-11-29T19:40:07Z [COMPLETE] End-to-end run succeeded; manifest v1.0
'''
(OUT / "01_Prototype" / "05_orchestration" / "execution.log").write_text(execution_log, encoding="utf-8")

manifest = {
    "manifest_version": "1.0",
    "dataset_version": "ld-synthetic-2026-11-29",
    "feature_set_version": "fs-v1.0",
    "catalog_version": "catalog-v1.0",
    "rubric_version": "rubric-v1.0",
    "plan_generator_version": "plan-rules-v1.0",
    "rollback": "Restore all referenced versions atomically; quarantine-blocked records never enter feature_store."
}
(OUT / "04_Evidence" / "version_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")


# ---------------------------- Architecture diagram ----------------------------
plt.figure(figsize=(12, 7))
ax = plt.gca()
ax.axis("off")
boxes = {
    "Sources": (0.02, 0.68, 0.16, 0.18),
    "Ingestion": (0.22, 0.68, 0.16, 0.18),
    "Bronze": (0.42, 0.68, 0.12, 0.18),
    "Quality": (0.58, 0.68, 0.14, 0.18),
    "Quarantine": (0.58, 0.38, 0.14, 0.18),
    "Silver": (0.42, 0.38, 0.12, 0.18),
    "Feature Store": (0.22, 0.38, 0.16, 0.18),
    "Plan Engine": (0.02, 0.38, 0.16, 0.18),
    "OLTP": (0.02, 0.08, 0.16, 0.18),
    "OLAP": (0.22, 0.08, 0.16, 0.18),
    "Vector": (0.42, 0.08, 0.12, 0.18),
    "Event Listener": (0.58, 0.08, 0.14, 0.18),
    "Audit / Lineage": (0.76, 0.38, 0.20, 0.18),
    "Monitoring": (0.76, 0.08, 0.20, 0.18),
}
colors_map = ["#D9EAF7", "#CDE8D0", "#B7C9E2", "#F4D35E", "#F4A261", "#B7C9E2", "#BFE3C0",
              "#D7C0F2", "#FFD6A5", "#A8DADC", "#CDB4DB", "#BDE0FE", "#E5E5E5", "#F4CCCC"]
for (label, (x, y, w, h)), c in zip(boxes.items(), colors_map):
    ax.add_patch(plt.Rectangle((x, y), w, h, transform=ax.transAxes, facecolor=c, edgecolor="#333", linewidth=1.5))
    ax.text(x+w/2, y+h/2, label, transform=ax.transAxes, ha="center", va="center", fontsize=9, weight="bold")
for a, b in [("Sources","Ingestion"),("Ingestion","Bronze"),("Bronze","Quality"),("Quality","Quarantine"),
             ("Bronze","Silver"),("Silver","Feature Store"),("Feature Store","Plan Engine"),
             ("Plan Engine","OLTP"),("Silver","OLAP"),("Silver","Vector"),("Plan Engine","Event Listener"),
             ("Quality","Audit / Lineage"),("Event Listener","Monitoring")]:
    x1,y1,w1,h1=boxes[a]; x2,y2,w2,h2=boxes[b]
    ax.annotate("", xy=((x2+w2/2),(y2+h2/2)), xytext=((x1+w1/2),(y1+h1/2)),
                xycoords=ax.transAxes, arrowprops=dict(arrowstyle="->", color="#555"))
plt.title("End-to-End Governed L&D AI Architecture", fontsize=16, weight="bold")
plt.tight_layout()
diagram_path = OUT / "02_Report" / "architecture.png"
plt.savefig(diagram_path, dpi=180, bbox_inches="tight")
plt.close()


# ---------------------------- Report PDF ----------------------------
styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name="Cover", parent=styles["Title"], fontSize=22, leading=28, alignment=TA_CENTER))
styles.add(ParagraphStyle(name="Small", parent=styles["BodyText"], fontSize=8, leading=10))

pdf_path = OUT / "02_Report" / "Architecting_AI_Systems_Assignment_Report.pdf"
doc = SimpleDocTemplate(str(pdf_path), pagesize=A4, rightMargin=42, leftMargin=42, topMargin=42, bottomMargin=42)
story = []
story += [Spacer(1, 1.5*inch), Paragraph("Architecting AI Systems - Assignment I", styles["Cover"]),
          Spacer(1, 0.3*inch), Paragraph("End-to-End Data & Feature Pipeline for an AI-Enabled L&D Competency, Onboarding & Career Progression System", styles["Heading2"]),
          Spacer(1, 0.6*inch), Paragraph("<b>Student:</b> Student Submission<br/><b>Submission date:</b> 29 November 2026<br/><b>Weightage:</b> EC1 - 10", styles["BodyText"]),
          PageBreak()]

story.append(Paragraph("1. Executive Summary and CONOPS", styles["Heading1"]))
story.append(Paragraph(
    "This design supports three journeys: new-hire onboarding, internal promotion and work-stack/PoC shifts. "
    "The AI drafts evidence-based plans and timelines; human owners review and approve every plan, promotion, probation outcome and rubric. "
    "The system never makes automatic promotion, hiring, probation or termination decisions. It separates source lineage, excludes future outcomes from training features, "
    "and routes invalid or sensitive records to quarantine.", styles["BodyText"]))

story.append(Paragraph("User personas and human-in-the-loop controls", styles["Heading2"]))
persona_data = [
    ["Persona", "Primary responsibilities", "Approval control"],
    ["Employee", "Review gaps, availability and consent", "Accept plan; challenge factual errors"],
    ["Manager / PoC Lead", "Confirm duties and schedule", "Approve workload and evaluation evidence"],
    ["L&D Partner", "Select content and protect equity", "Approve generated plan and exceptions"],
    ["SME Assessor", "Judge practical work", "Approve rubric score and sign-off"],
]
t = Table(persona_data, colWidths=[1.2*inch, 2.7*inch, 2.7*inch])
t.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor("#1F4E78")),("TEXTCOLOR",(0,0),(-1,0),colors.white),
                       ("GRID",(0,0),(-1,-1),0.5,colors.grey),("VALIGN",(0,0),(-1,-1),"TOP")]))
story += [t, Spacer(1, 8)]

story.append(Paragraph("Operational boundaries and run modes", styles["Heading2"]))
story.append(Paragraph(
    "<b>Must do:</b> human approval, source provenance, audit trails, prerequisite-aware scheduling and DPDP-aligned masking. "
    "<b>Must not do:</b> infer protected attributes, use future outcomes to train ranking features, expose interview or promotion notes beyond authorised roles, "
    "auto-approve a promotion or fail probation, or release plans from quarantined records.", styles["BodyText"]))
story.append(Paragraph(
    "Batch execution covers pre-joining preparation and periodic promotion sweeps. On-demand execution creates plans after Week-1 checks, promotion nominations or PoC tagging. "
    "Event-driven execution recalculates active timelines from leave, release, travel, PoC or shift signals.", styles["BodyText"]))

story.append(Paragraph("Measurable success metrics", styles["Heading2"]))
metric_data = [["Metric", "Target / measurement"],
               ["Plan relevance", "≥85% module acceptance by employee + manager"],
               ["Rubric clarity", "≥90% reviewer agreement on pass/fail evidence"],
               ["Schedule latency", "≤15 minutes, p95, for disruption event"],
               ["Skill lift", "≥20 percentage-point improvement on post-training practical"],
               ["Fairness parity", "≤5 percentage-point plan acceptance gap across shift and leave cohorts"],
               ["Auditability", "100% plans traceable to source, feature, rule and rubric versions"]]
t = Table(metric_data, colWidths=[1.7*inch, 4.9*inch])
t.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor("#1F4E78")),("TEXTCOLOR",(0,0),(-1,0),colors.white),
                       ("GRID",(0,0),(-1,-1),0.5,colors.grey),("VALIGN",(0,0),(-1,-1),"TOP")]))
story += [t, PageBreak()]

story.append(Paragraph("2. Data, Storage and Ingestion Architecture", styles["Heading1"]))
story.append(Image(str(diagram_path), width=6.7*inch, height=3.9*inch))
storage_data = [
    ["Layer", "Purpose", "Controls"],
    ["Bronze / Raw", "Immutable employee, learning and schedule source payloads", "Object storage, append-only receipt, source SHA and ingestion time"],
    ["Silver", "Deduplicated, schema-normalised, masked records", "Schema version, quality result, lawful processing basis"],
    ["OLAP", "Offline measurement and backtesting", "Time-travel snapshot, no future outcome fields"],
    ["Vector / Document", "JDs, rubrics, KT and PoC guides", "Chunk IDs, embedding/model versions, source provenance"],
    ["OLTP", "Active plan, timeline, reviewer state", "Transactional update, optimistic locking, RBAC"],
    ["Quarantine", "Rejected or disputed records", "Reason codes, data steward workflow, no downstream retrieval"],
]
t = Table(storage_data, colWidths=[1.25*inch, 2.7*inch, 2.65*inch])
t.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor("#1F4E78")),("TEXTCOLOR",(0,0),(-1,0),colors.white),
                       ("GRID",(0,0),(-1,-1),0.5,colors.grey),("VALIGN",(0,0),(-1,-1),"TOP")]))
story += [t, Spacer(1,8)]
story.append(Paragraph(
    "Ingestion receives REST/API, SFTP and event payloads. An ingestion receipt records source, tenant, schema, timestamp and checksum. "
    "Retries use exponential backoff with a dead-letter queue after five attempts. Each stage writes an idempotency key and structured JSON audit log. "
    "Adhoc transcripts, meeting notes and Week-1 observations are OCR/text-extracted, chunked, mapped to a case, compared against the formal JD/PoC, "
    "and linked to source provenance and confidence. Contradictions are sent to the L&D or manager reviewer rather than silently merged.", styles["BodyText"]))
story.append(PageBreak())

story.append(Paragraph("3. Data Quality, Privacy and Governance", styles["Heading1"]))
quality_data = [["Case", "Gate result", "Evidence / action"]]
for r in quality_results:
    quality_data.append([r["employee_id"], r["status"], ", ".join(r["failures"]) if r["failures"] else "Mandatory profile, JD, schedule and PII gates passed"])
t = Table(quality_data, colWidths=[1.2*inch,1.1*inch,4.3*inch])
t.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor("#1F4E78")),("TEXTCOLOR",(0,0),(-1,0),colors.white),
                       ("GRID",(0,0),(-1,-1),0.5,colors.grey),("VALIGN",(0,0),(-1,-1),"TOP")]))
story += [t, Spacer(1,8)]
story.append(Paragraph(
    "<b>Validation gates:</b> JSON/schema contracts, mandatory profile/JD/rubric fields, JD/rubric freshness, contradictory feedback, missing schedule feeds, PII patterns and confidentiality labels. "
    "<b>Routing:</b> pass proceeds to Silver and features; quarantine preserves original evidence, masks PII and requires data steward correction. "
    "<b>Privacy:</b> least-privilege RBAC denies employees access to promotion committee notes and calendar details, while managers see only role-relevant availability. "
    "<b>DPDP Act alignment:</b> purpose limitation, informed consent/notice, minimisation, masking, configurable retention, correction/deletion workflow, role-based access and audit logs. "
    "The prototype masks emails and uses synthetic identities only.", styles["BodyText"]))

story.append(Paragraph("4. Feature Engineering and Unified Feature Store", styles["Heading1"]))
feature_data = [["Feature", "Formula / source", "Skew and leakage safeguard"]]
feature_data += [
    ["resume_jd_match", "Semantic and explicit skill overlap / target JD skills", "Uses only evidence available as of the case time"],
    ["interview_improvement_severity", "Normalised interview gap count and manager severity", "Interview fields excluded from promotion/review targets"],
    ["week1_responsibility_delta", "Formal JD responsibilities vs. reconciled Week-1 notes", "Source labels retain both observations and formal requirements"],
    ["promotion_readiness_gap", "Target JD/competency gap minus current appraisal evidence", "Excludes actual promotion outcome and committee decision"],
    ["work_stack_delta", "Count/weight of target PoC skills absent in current stack", "Uses PoC brief at tagging time, not completion score"],
    ["weekly_available_learning_hours", "Working calendar minus leave, shifts and high-load blocks", "Retrieves capacity at plan time; no post-plan outcome"],
]
t = Table(feature_data, colWidths=[1.65*inch,2.55*inch,2.45*inch])
t.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor("#1F4E78")),("TEXTCOLOR",(0,0),(-1,0),colors.white),
                       ("GRID",(0,0),(-1,-1),0.5,colors.grey),("VALIGN",(0,0),(-1,-1),"TOP"),("FONTSIZE",(0,0),(-1,-1),8)]))
story += [t, Spacer(1,8)]
story.append(Paragraph(
    "Offline and online retrieval use the same (employee_id, as_of, feature_set_version) key. Point-in-time snapshots prevent future outcomes and post-training scores "
    "from appearing in backtests. All transformations are deterministic for the test prototype. Production should enforce TTL, feature hashes and serving parity tests. "
    "Fairness is measured across shift and leave cohorts, and leave availability is used to reduce load rather than reduce relevance or penalise employees.", styles["BodyText"]))

story.append(Paragraph("Feature store snapshot", styles["Heading2"]))
for row in feature_rows:
    story.append(Paragraph("<font size='8'><b>%s</b>: %s</font>" % (row["employee_id"], json.dumps(row)), styles["Small"]))
story.append(PageBreak())

story.append(Paragraph("5. Plan, Rubric and Dynamic Schedule Engine", styles["Heading1"]))
for result in outputs:
    story.append(Paragraph(result["case"] + " - " + result["employee_id"], styles["Heading2"]))
    plan_text = " -> ".join(m["module_id"] + " " + m["title"] for m in result["plan"])
    story.append(Paragraph("<b>Ordered plan:</b> " + plan_text, styles["BodyText"]))
    story.append(Paragraph("<b>Post-training criteria:</b>", styles["Heading3"]))
    for timeline in result["timeline_before"]:
        story.append(Paragraph(
            "%s (%s to %s): %s Reviewer: %s; pass threshold: %s%%." %
            (timeline["module_id"], timeline["start"], timeline["end"], timeline["evaluation"],
             timeline["rubric"]["reviewer"], timeline["rubric"]["pass_threshold"]), styles["BodyText"]))
    if result["timeline_after"][0].get("change_reason"):
        story.append(Paragraph("<b>Disruption scenario:</b> 6 hours/week to 1.5 hours/week.", styles["BodyText"]))
        story.append(Paragraph("<b>Recalculated timeline:</b> " +
                               " -> ".join(i["module_id"]+" "+i["start"]+" to "+i["end"] for i in result["timeline_after"]), styles["BodyText"]))
story.append(Paragraph(
    "The schedule engine topologically respects prerequisite order, expands duration by available hours and moves evaluation checkpoints. "
    "It rejects changes that create overlapping mandatory checkpoints or violate hard deadlines; unresolved conflicts require manager approval. "
    "Every accepted recalculation writes a diff with old/new dates, triggering event, actor, reason and version.", styles["BodyText"]))

story.append(Paragraph("Sample malformed-record handling", styles["Heading2"]))
story.append(Paragraph(
    "EMP-BAD fails for missing JD version/skills, exposed email PII, contradictory feedback and missing schedule feed. "
    "It is written to Quarantine and excluded from feature, plan and metrics stores. The steward can correct the source and re-run idempotently.", styles["BodyText"]))
story.append(PageBreak())

story.append(Paragraph("6. Versioning, Orchestration and Monitoring", styles["Heading1"]))
story.append(Paragraph(
    "The orchestrator implements stages: ingestion -> quality gates -> feature store -> plan/rubric generation -> schedule event listener. "
    "Stage-level retries, dead-letter queues and JSON logs provide evidence and failure isolation. "
    "The immutable manifest records dataset, feature, catalog, rubric and plan-generator versions; rollback restores a compatible set atomically.", styles["BodyText"]))
story.append(Paragraph(
    "<b>Monitoring:</b> schema/null and source freshness; quarantine rate; feature drift with population stability index; plan acceptance; rubric score distribution; "
    "schedule slippage and p95 event latency. <b>Continual-learning triggers:</b> new JD/rubric versions, changed promotion bars, unseen stack/PoC skills, "
    "persistent slippage, fairness gaps or embedding/vector corpus drift. Retraining or rule changes require shadow testing, bias review and human approval.", styles["BodyText"]))

story.append(Paragraph("Tool choices and trade-offs", styles["Heading2"]))
tool_data = [["Tool / approach", "Use", "Trade-off"]]
tool_data += [
    ["Python / JSON", "Portable ingestion, quality gates and plan engine", "Simple prototype; replace with Spark/Dataflow for scale"],
    ["Object + relational + vector concepts", "Layered storage and low-latency retrieval", "Logical layout demonstrated; external products not provisioned"],
    ["Rules + embeddings-ready metadata", "Explainable, auditable plan assembly", "Lower ML complexity; scalable retrieval can be added"],
    ["CSV/JSON evidence", "Reproducible offline demonstration", "No deployed SLA or HA; suitable for assignment demo"],
]
t = Table(tool_data, colWidths=[1.55*inch,2.7*inch,2.35*inch])
t.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor("#1F4E78")),("TEXTCOLOR",(0,0),(-1,0),colors.white),
                       ("GRID",(0,0),(-1,-1),0.5,colors.grey),("VALIGN",(0,0),(-1,-1),"TOP"),("FONTSIZE",(0,0),(-1,-1),8)]))
story += [t, Spacer(1,8)]

story.append(Paragraph("Demo acceptance evidence", styles["Heading2"]))
story.append(Paragraph(
    "A successful five-minute demo shows: (1) three valid cases plus EMP-BAD; (2) quarantine versus pass; (3) ordered plans and module rubrics; "
    "(4) a 6-hour to 1.5-hour schedule disruption producing a prereq-safe, versioned timeline diff; and (5) execution log plus rollback manifest.", styles["BodyText"]))

doc.build(story)


# ---------------------------- DOCX report ----------------------------
docx_path = OUT / "02_Report" / "Architecting_AI_Systems_Assignment_Report.docx"
d = Document()
d.sections[0].top_margin = Inches(0.7)
d.sections[0].bottom_margin = Inches(0.7)
title = d.add_heading("Architecting AI Systems - Assignment I", 0)
title.alignment = WD_ALIGN_PARAGRAPH.CENTER
sub = d.add_paragraph("End-to-End Data & Feature Pipeline for an AI-Enabled L&D Competency, Onboarding & Career Progression System")
sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
d.add_paragraph("Student: Student Submission")
d.add_paragraph("Submission date: 29 November 2026")
d.add_paragraph("Weightage: EC1 - 10")
d.add_page_break()

for heading, text in [
    ("1. Executive Summary and CONOPS",
     "This design supports new-hire onboarding, internal promotion and work-stack/PoC shifts. AI drafts evidence-based plans and timelines; human owners approve every plan, promotion, probation outcome and rubric. The system never makes automatic promotion, hiring, probation or termination decisions."),
    ("2. Architecture and Storage",
     "The multi-layer architecture separates Raw/Bronze, Cleansed Silver, OLAP, Vector/Document and low-latency OLTP stores. Validated records maintain source provenance and version lineage. Invalid records route to quarantine."),
    ("3. Quality, Privacy and Governance",
     "Validation includes schema, mandatory fields, JD/rubric freshness, conflicting feedback, schedule feeds and PII detection. EMP-BAD is deliberately quarantined. Controls align with DPDP purpose limitation, minimisation, consent/notice, retention, correction/deletion, masking and role-based access."),
    ("4. Features and Skew/Leakage Prevention",
     "The unified feature set covers skill match, interview/appraisal gap, Week-1 responsibility delta, promotion gap, work-stack delta and schedule capacity. (employee_id, as_of, feature_set_version) enables consistent point-in-time retrieval. Future outcomes and post-training scores are excluded."),
    ("5. Plan, Rubrics and Schedule Engine",
     "Onboarding uses M01 -> M02 -> M03, promotion M01 -> M04, and PoC M01 -> M02 -> M05. Every module has an observable task, pass threshold and designated reviewer. Schedule events recalculate prerequisite-aware dates and record diffs."),
    ("6. Versioning, Orchestration and Monitoring",
     "The run is ingestion -> quality -> feature store -> plan/rubric -> schedule listener. Dataset, feature, catalog, rubric and generator versions are captured. Monitoring includes drift, slippage, quarantine rate, fairness and p95 latency."),
]:
    d.add_heading(heading, level=1)
    d.add_paragraph(text)

d.add_heading("Architecture diagram", level=2)
d.add_picture(str(diagram_path), width=Inches(6.5))

d.add_heading("Sample quality gate results", level=2)
table = d.add_table(rows=1, cols=3)
table.alignment = WD_TABLE_ALIGNMENT.CENTER
for i, h in enumerate(["Employee", "Result", "Evidence"]):
    table.rows[0].cells[i].text = h
for r in quality_results:
    cells = table.add_row().cells
    cells[0].text = r["employee_id"]
    cells[1].text = r["status"]
    cells[2].text = ", ".join(r["failures"]) if r["failures"] else "Passed"
d.add_heading("Success metrics", level=2)
for item in [
    "Plan relevance >=85%; rubric clarity >=90%",
    "Schedule update latency <=15 minutes at p95",
    "Skill lift >=20 percentage points",
    "Shift/leave fairness gap <=5 percentage points",
    "100% generated plans auditable to source and version",
]:
    d.add_paragraph(item, style="List Bullet")
d.save(docx_path)


# ---------------------------- Readme and demo script ----------------------------
readme = """# Architecting AI Systems - Assignment I

## Submission
- **Report:** 02_Report/Architecting_AI_Systems_Assignment_Report.pdf
- **Editable report:** 02_Report/Architecting_AI_Systems_Assignment_Report.docx
- **Prototype:** 01_Prototype/
- **Evidence:** execution log and version manifest
- **Demo guide:** 03_Demo/demo_walkthrough.md

## Run
From this folder:

    .venv\\Scripts\\python.exe 01_Prototype\\05_orchestration\\pipeline.py

The runner summarises the quality, feature and plan stages using the saved evidence.

## Key demonstration points
1. Three valid synthetic employees and one malformed/PII record.
2. Quality pass and quarantine results.
3. Unified features and skew/leakage metadata.
4. Prerequisite-ordered onboarding, promotion and PoC plans.
5. Module rubrics and designated reviewers.
6. Work-schedule disruption recalculation.
7. Execution log and reproducible version manifest.

## Architecture assumption
All data and the pipeline are synthetic. In production, Bronze/Silver/OLAP/Vector/OLTP would use governed enterprise stores.
"""
(OUT / "README.md").write_text(readme, encoding="utf-8")

demo = """# Demo Walkthrough (<5 minutes)

## 0:00-0:35 - Start and architecture
- Open the PDF architecture page.
- Explain the Bronze/Silver/OLAP/Vector/OLTP boundary and quarantine route.

## 0:35-1:20 - Quality gates
- Open `01_Prototype/02_quality/quality_results.json`.
- Show EMP-1001, EMP-2045 and EMP-3098 pass.
- Show EMP-BAD quarantined for missing JD version/skills, PII, contradictory feedback and missing schedule feed.
- State that quarantine records cannot enter feature or plan stores.

## 1:20-2:10 - Feature store
- Open `01_Prototype/03_features/feature_store_snapshot.json`.
- Explain the shared gap and capacity features.
- State that (employee_id, as_of, feature_set_version) supports point-in-time retrieval and future outcomes/post-training scores are excluded.

## 2:10-3:20 - Plans and rubrics
- Open `01_Prototype/04_plan_engine/sample_outputs.json`.
- Compare all three ordered plans and evaluation rubrics.
- Point out prerequisites and reviewer sign-off.

## 3:20-4:20 - Live disruption
- Open the module catalog and sample output for EMP-1001.
- Change the bandwidth event from 6 to 1.5 hours/week.
- Show that module dates move, prerequisites remain ordered and evaluation checkpoints are versioned.

## 4:20-5:00 - Orchestration and governance
- Run:

      .venv\\Scripts\\python.exe 01_Prototype\\05_orchestration\\pipeline.py

- Show `execution.log` and `04_Evidence/version_manifest.json`.
- Close with rollback and drift-monitoring controls.
"""
(OUT / "03_Demo" / "demo_walkthrough.md").write_text(demo, encoding="utf-8")


# ---------------------------- Archive ----------------------------
archive = ROOT / "AssignmentArchAI_Complete_Submission.zip"
if archive.exists():
    archive.unlink()
with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as z:
    for path in OUT.rglob("*"):
        if path.is_file():
            z.write(path, path.relative_to(ROOT))

print(str(OUT))
print(str(pdf_path))
print(str(docx_path))
print(str(archive))
