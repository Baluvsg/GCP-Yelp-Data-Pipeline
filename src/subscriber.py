"""
Pub/Sub subscriber -> Google Cloud Storage.

Listens on a Pub/Sub subscription and appends every incoming message as a
new row to a single CSV object in a GCS bucket. This is the "final" version
of the subscriber (see Details.txt from the original project) -- earlier
draft versions (up.py, up3.py, sub.py, sub-bucket_uploader.py) are kept
under experiments/ for reference.

Configuration is read from environment variables so the script is portable
across machines/projects -- in the original coursework version these were
hardcoded (project ID, bucket name, etc.), which is fine for a one-off
academic run but not for sharing the code.

Known limitation (kept intentionally, not silently "fixed"):
write_to_gcs() re-downloads and re-uploads the *entire* growing CSV blob on
every single incoming message. That's O(n^2) I/O for n messages, and it's
how the original project worked. For a larger dataset or a longer-running
stream this would need to change (e.g. write to multiple small objects, or
switch to BigQuery streaming inserts) -- see the README's "Possible
Improvements" section.
"""

import os

from google.cloud import pubsub_v1
from google.cloud import storage

PROJECT_ID = os.environ.get("GCP_PROJECT_ID", "your-gcp-project-id")
SUBSCRIPTION_ID = os.environ.get("PUBSUB_SUBSCRIPTION_ID", "yelp-stream-sub")
GCS_BUCKET_NAME = os.environ.get("GCS_BUCKET_NAME", "your-gcs-bucket-name")
GCS_FILE_PATH = os.environ.get("GCS_FILE_PATH", "yelp_business_data.csv")
TIMEOUT_SECONDS = float(os.environ.get("SUBSCRIBER_TIMEOUT", "3000.0"))

# Column header written the first time the output file is created in GCS.
# Matches the columns used in the Yelp Open Dataset "business" CSV export.
CSV_COLUMNS = (
    "business_id,name,address,city,state,postal_code,latitude,longitude,"
    "stars,review_count,is_open,attributes,categories,hours"
)


def write_to_gcs(data: str, bucket_name: str, file_path: str) -> None:
    """Append a single decoded Pub/Sub message as a row to a CSV file in GCS."""
    client = storage.Client()
    bucket = client.bucket(bucket_name)
    blob = bucket.blob(file_path)

    if not blob.exists():
        blob.upload_from_string(CSV_COLUMNS + "\n", content_type="text/csv")
        print(f"Column headers written to {file_path} in bucket {bucket_name}.")

    existing_data = blob.download_as_text() if blob.exists() else ""
    new_data = existing_data + data + "\n"
    blob.upload_from_string(new_data, content_type="text/csv")

    print(f"Message written to {file_path} in bucket {bucket_name}.")


def make_callback(bucket_name: str, file_path: str):
    def callback(message):
        try:
            decoded_message = message.data.decode("utf-8")
            write_to_gcs(decoded_message, bucket_name, file_path)
            message.ack()
        except Exception as ex:  # noqa: BLE001 - mirrors the original project's broad catch
            print(f"Error processing message: {ex}")
            message.nack()

    return callback


def main() -> None:
    subscriber = pubsub_v1.SubscriberClient()
    subscription_path = subscriber.subscription_path(PROJECT_ID, SUBSCRIPTION_ID)

    callback = make_callback(GCS_BUCKET_NAME, GCS_FILE_PATH)
    streaming_pull_future = subscriber.subscribe(subscription_path, callback=callback)
    print(f"Listening for messages on {subscription_path}...")

    try:
        streaming_pull_future.result(timeout=TIMEOUT_SECONDS)
    except Exception as ex:  # noqa: BLE001
        streaming_pull_future.cancel()
        print(f"Error: {ex}")

    print("Done")


if __name__ == "__main__":
    main()
