from google.cloud import storage

gcs_bucket_name = 'your-gcs-bucket-name'
gcs_file_path = 'data_new'

def upload_to_gcs(data):
    client = storage.Client()
    bucket = client.bucket(gcs_bucket_name)
    blob = bucket.blob(gcs_file_path)

    existing_data = blob.download_as_text() if blob.exists() else ''
    new_data = existing_data + data + '\n'

    blob.upload_from_string(new_data)
    print(f"Message written to {gcs_file_path} in bucket {gcs_bucket_name}.")

if __name__ == "__main__":
    # This condition ensures that if this file is run directly, it will execute the upload_to_gcs function.
    # If imported as a module, it won't execute automatically.
    pass
