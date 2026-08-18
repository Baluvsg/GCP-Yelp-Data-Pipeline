"""
Airflow DAG: load the Yelp business CSV from GCS into BigQuery.

This is the DAG referenced as "airflow-1.py" in the original project notes.

Changes from the original file:
- Removed an unused, broken import (`from
  airflow.providers.google.cloud.transfers.pubsub_to_gcs import
  PubSubToGCSOperat` -- the class name was truncated and it was never used
  in the DAG body).
- Filled in the real BigQuery schema (the file on disk had a placeholder
  `Column1`/`Column2` schema; the project report's screenshot of the same
  operator shows the full schema below, which matches what was actually
  used to produce the project's results).
No other logic was changed.
"""

import os
from datetime import datetime, timedelta

from airflow import DAG
from airflow.providers.google.cloud.transfers.gcs_to_bigquery import GCSToBigQueryOperator

PROJECT_ID = os.environ.get("GCP_PROJECT_ID", "your-gcp-project-id")
GCS_BUCKET = os.environ.get("GCS_BUCKET_NAME", "your-gcs-bucket-name")
GCS_SOURCE_OBJECT = os.environ.get(
    "GCS_SOURCE_OBJECT", "yelp_business_data/yelp_academic_dataset_business.csv"
)
BQ_DATASET = os.environ.get("BQ_DATASET", "your_dataset")
BQ_TABLE = os.environ.get("BQ_TABLE", "your_table")

default_args = {
    "owner": "BRS",
    "depends_on_past": False,
    "start_date": datetime(2023, 12, 18),
    "retries": 1,
    "retry_delay": timedelta(minutes=1),
}

dag = DAG("gcs_to_bigquery_dag", default_args=default_args, schedule_interval="@once")

gcs_to_bq_task = GCSToBigQueryOperator(
    task_id="gcs_to_bigquery_task",
    bucket=GCS_BUCKET,
    source_objects=[GCS_SOURCE_OBJECT],
    destination_project_dataset_table=f"{PROJECT_ID}.{BQ_DATASET}.{BQ_TABLE}",
    schema_fields=[
        {"name": "business_id", "type": "STRING"},
        {"name": "name", "type": "STRING"},
        {"name": "address", "type": "STRING"},
        {"name": "city", "type": "STRING"},
        {"name": "state", "type": "STRING"},
        {"name": "postal_code", "type": "STRING"},
        {"name": "latitude", "type": "FLOAT"},
        {"name": "longitude", "type": "FLOAT"},
        {"name": "stars", "type": "FLOAT"},
        {"name": "review_count", "type": "INTEGER"},
        {"name": "is_open", "type": "BOOLEAN"},
        {"name": "attributes", "type": "STRING"},
        {"name": "categories", "type": "STRING"},
        {"name": "hours", "type": "STRING"},
    ],
    create_disposition="CREATE_IF_NEEDED",
    skip_leading_rows=1,
    write_disposition="WRITE_TRUNCATE",
    dag=dag,
)

gcs_to_bq_task
