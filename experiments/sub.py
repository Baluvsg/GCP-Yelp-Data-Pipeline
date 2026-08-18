from google.cloud import pubsub_v1

project_id = "your-gcp-project-id"
subscription_id = "yelp-stream-sub"
timeout = 3000.0  # Timeout in seconds

subscriber = pubsub_v1.SubscriberClient()
subscription_path = subscriber.subscription_path(project_id, subscription_id)

def callback(message):
    try:
        decoded_message = message.data.decode('utf-8')
        print(f"Received message: {decoded_message}")
        message.ack()
        # Call the function to load data to GCS
        gcs_loader.upload_to_gcs(decoded_message)
    except Exception as ex:
        print(f"Error processing message: {ex}")
        message.nack()

streaming_pull_future = subscriber.subscribe(subscription_path, callback=callback)
print(f"Listening for messages on {subscription_path}...")

try:
    streaming_pull_future.result(timeout=timeout)
except Exception as ex:
    streaming_pull_future.cancel()
    print(f"Error: {ex}")
