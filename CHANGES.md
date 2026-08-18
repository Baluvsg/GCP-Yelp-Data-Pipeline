# Changes made while preparing this repo for publication

This document exists so nothing in the cleanup is opaque. It lists every
non-cosmetic change made to the original coursework code, why, and whether
it affects behavior.

| File | Change | Why | Changes behavior? |
|---|---|---|---|
| `src/subscriber.py` (from `up2.py`) | Hardcoded project ID / bucket / file path replaced with environment variables (with the original values as fallback-free placeholders). Added docstring and a comment explicitly flagging the O(n²) read-modify-write pattern in `write_to_gcs()` as a known limitation. | Portability; honesty about a real limitation rather than silently rewriting it. | No — same logic, same inefficiency, just configurable and documented. |
| `src/publisher.ipynb` (from `ABCD.ipynb`) | Hardcoded project ID / topic / CSV path replaced with environment variables. Saved output trimmed from ~530KB to a 6-line sample plus a note about the full run. | Portability, repo size/readability. | No — same publishing logic; only the *saved output artifact* was trimmed, not re-run or altered. |
| `dags/gcs_to_bigquery_dag.py` (from `airflow-1.py`) | (1) Removed an unused, broken import (`PubSubToGCSOperat`, truncated and never referenced). (2) Replaced the placeholder `Column1`/`Column2` BigQuery schema with the full schema shown in the project report's screenshot of this same operator, which matches the schema that appears to have actually been used to produce the project's real results (populated Looker Studio map, working queries). (3) Hardcoded project/bucket/dataset/table replaced with environment variables. | (1) is dead code removal. (2) resolves a real discrepancy between the saved file and what was documented as having run — see the audit notes; you confirmed the report's fuller schema is the one to use. (3) portability. | (2) is the only change that could affect behavior if run against real data with fewer/more columns than before — this now matches the schema documented as actually used. |
| `dags/pubsub_to_gcs_dag.py` (from `airflow-3_sub_to_gcs.py`) | Updated `PythonOperator` import path from the deprecated `airflow.operators.python_operator` to `airflow.operators.python`. Hardcoded values replaced with environment variables. Added `catchup=False`. | The old import path is removed in current Airflow versions; without this the DAG would fail to import at all today. | No functional change to the task logic — only makes the DAG importable on current Airflow. |
| `sql/business_queries.sql` (from the report text) | Extracted verbatim from the PDF report; no changes to the SQL itself. | Make the queries reviewable as code instead of only existing as report screenshots. | No. |
| `docs/apps_script_send_report.gs` | Transcribed from a report screenshot (no source file existed in the original project folder). The real recipient email (a teammate's personal Gmail address) was replaced with `recipient@example.com`. | The Apps Script component was previously only visible as an image; and the real email should not be published. | No — same script logic, only the hardcoded recipient value changed. |
| `experiments/pubsub_sub.ipynb` | Saved cell **output was deleted** (code unchanged). | The original output revealed field names matching a GCP service-account credentials file (see audit notes) — not safe to publish even without the actual secret values. | No — this only removes a saved output artifact, not code. |
| All files | Hardcoded GCP project ID, bucket names, and similar academic-project-specific identifiers replaced with placeholders / environment variables throughout. | These identify a real (if non-secret) GCP project; standard practice not to publish them. | No. |
| — | `Codes/DE2_FInal.zip` (a duplicate copy of the FInal folder) excluded entirely. | No unique content. | N/A |
| — | Original PDF report, PPTX slides, and demo video excluded entirely (per your decision). | Contains a teammate's personal email and team-authorship framing you asked to keep out of the public repo. | N/A |

Nothing else was rewritten, restructured, or re-architected. The
methodology (Pub/Sub-simulated streaming → GCS → BigQuery → Looker Studio /
Apps Script, orchestrated by Airflow) is unchanged from the original
project.
