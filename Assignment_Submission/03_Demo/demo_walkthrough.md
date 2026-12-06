# Demo Walkthrough (<5 minutes)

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

      .venv\Scripts\python.exe 01_Prototype\05_orchestration\pipeline.py

- Show `execution.log` and `04_Evidence/version_manifest.json`.
- Close with rollback and drift-monitoring controls.
