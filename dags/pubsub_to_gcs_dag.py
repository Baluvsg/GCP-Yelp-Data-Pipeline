"""
Airflow DAG: subscribe to the Yelp Pub/Sub stream and upload to GCS.

This wraps the same logic as src/subscriber.py in a PythonOperator so it can
be scheduled and monitored through Airflow / Cloud Composer instead of being
run as a standalone script. This is the DAG version referenced as
"airflow-3_sub_to_gcs.py" in the original project notes.

Change from the original file: the import path for PythonOperator has been
updated from the deprecated `airflow.operators.python_operator` to the
current `airflow.operators.python`, since the old path is removed in recent
Airflow versions. No behavioral change.
"""

import os
from datetime import datetime, timedelta

from airflow import DAG
from airflow.operators.python import PythonOperator
from google.cloud import pubsub_v1, storage

PROJECT_ID = os.environ.get("GCP_PROJECT_ID", "your-gcp-project-id")
SUBSCRIPTION_ID = os.environ.get("PUBSUB_SUBSCRIPTION_ID", "yelp-stream-sub")
GCS_BUCKET_NAME = os.environ.get("GCS_BUCKET_NAME", "your-gcs-bucket-name")
GCS_FILE_PATH = os.environ.get("GCS_FILE_PATH", "yelp_business_data.csv")
TIMEOUT_SECONDS = 3000.0


def callback(message):
    try:
        decoded_message = message.data.decode("utf-8")
        write_to_gcs(decoded_message)
        message.ack()
    except Exception as ex:  # noqa: BLE001
        print(f"Error processing message: {ex}")
        message.nack()


def write_to_gcs(data: str) -> None:
    """Write data to a CSV file in GCS."""
    client = storage.Client()
    bucket = client.bucket(GCS_BUCKET_NAME)
    blob = bucket.blob(GCS_FILE_PATH)

    if not blob.exists():
        columns = (
            "business_id,name,address,city,state,postal_code,latitude,longitude,"
            "stars,review_count,is_open,attributes,categories,hours"
        )
        blob.upload_from_string(columns + "\n", content_type="text/csv")

    existing_data = blob.download_as_text() if blob.exists() else ""
    new_data = existing_data + data + "\n"
    blob.upload_from_string(new_data, content_type="text/csv")


def subscribe_and_upload_to_gcs():
    subscriber = pubsub_v1.SubscriberClient()
    subscription_path = subscriber.subscription_path(PROJECT_ID, SUBSCRIPTION_ID)

    streaming_pull_future = subscriber.subscribe(subscription_path, callback=callback)
    print(f"Listening for messages on {subscription_path}...")

    try:
        streaming_pull_future.result(timeout=TIMEOUT_SECONDS)
    except Exception as ex:  # noqa: BLE001
        streaming_pull_future.cancel()
        print(f"Error: {ex}")

    print("Done")


default_args = {
    "owner": "airflow",
    "depends_on_past": False,
    "retries": 1,
    "retry_delay": timedelta(minutes=5),
    "start_date": datetime(2023, 1, 1),
}

dag = DAG(
    "pubsub_to_gcs",
    default_args=default_args,
    description="Subscribing to Pub/Sub and uploading to GCS",
    schedule_interval=timedelta(days=1),
    catchup=False,
)

pubsub_task = PythonOperator(
    task_id="pubsub_task",
    python_callable=subscribe_and_upload_to_gcs,
    dag=dag,
)

pubsub_task
