from google.cloud import pubsub_v1
from google.cloud import storage
import csv

project_id = "your-gcp-project-id"
subscription_id = "yelp-stream-sub"
timeout = 3000.0  # Timeout in seconds
subscriber = pubsub_v1.SubscriberClient()
subscription_path = subscriber.subscription_path(project_id, subscription_id)

# GCS settings
gcs_bucket_name = 'your-gcs-bucket-name'
gcs_file_path = 'data.csv'

def callback(message):
    try:
        # Decode the message data
        decoded_message = message.data.decode('utf-8')

        # Write the message to a CSV file in GCS
        write_to_gcs(decoded_message)

        # Acknowledge the message
        message.ack()
    except Exception as ex:
        print(f"Error processing message: {ex}")
        message.nack()

def write_to_gcs(data):
    """Write data to a CSV file in GCS."""
    client = storage.Client()
    bucket = client.bucket(gcs_bucket_name)
    blob = bucket.blob(gcs_file_path)

    # Prepare CSV writer and write data to CSV file
    with blob.open("w") as csv_file:
        csv_writer = csv.writer(csv_file)
        csv_writer.writerow(data.split(','))  # Assuming data is comma-separated

    print(f"Message written to {gcs_file_path} in bucket {gcs_bucket_name} as CSV.")

streaming_pull_future = subscriber.subscribe(subscription_path, callback=callback)
print(f"Listening for messages on {subscription_path}...")

try:
    streaming_pull_future.result(timeout=timeout)
except Exception as ex:
    streaming_pull_future.cancel()
    print(f"Error: {ex}")
