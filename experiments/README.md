# Experiments / earlier drafts

These are earlier iterations of the Pub/Sub publisher and subscriber logic,
kept for transparency about how the project actually developed. They are
**not** part of the working pipeline — `Details.txt` in the original
project explicitly identified `ABCD.ipynb` (now `src/publisher.ipynb`) and
`up2.py` (now `src/subscriber.py`) as the versions actually used.

| File | What it is |
|---|---|
| `pubsub_pub.ipynb` | An early JSON-based publisher draft. Its saved run ends in an unhandled `UnicodeDecodeError` — it never completed successfully and was abandoned in favor of the CSV-based approach in `src/publisher.ipynb`. |
| `pubsub_sub.ipynb` | An early subscriber draft. **Its original saved output has been removed** — it revealed field names consistent with a GCP service-account credentials file (see the project's audit notes), which is not something that should be published even with values redacted. The code itself is unchanged. |
| `sub.py` | An early subscriber variant that calls out to a separate `gcs_loader` module that doesn't exist in this repo — incomplete/non-functional as-is. |
| `sub-bucket_uploader.py` | An early subscriber variant using a different upload strategy. |
| `up.py` | A minimal early uploader helper. |
| `up3.py` | An early, generic (`<YOUR_PROJECT_ID>`-style) Airflow DAG template for GCS → BigQuery, using older `airflow.contrib` import paths. Superseded by `dags/gcs_to_bigquery_dag.py`. |

None of these were modified beyond replacing the hardcoded academic GCP
project ID / bucket name with placeholders, consistent with the rest of the
repo.
