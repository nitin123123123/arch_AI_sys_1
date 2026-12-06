# Architecting AI Systems - Assignment I

## Submission
- **Report:** 02_Report/Architecting_AI_Systems_Assignment_Report.pdf
- **Editable report:** 02_Report/Architecting_AI_Systems_Assignment_Report.docx
- **Prototype:** 01_Prototype/
- **Evidence:** execution log and version manifest
- **Demo guide:** 03_Demo/demo_walkthrough.md

## Run

From this folder:

    py -m pip install -r ..\requirements.txt
    .venv\Scripts\python.exe 01_Prototype\05_orchestration\pipeline.py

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
