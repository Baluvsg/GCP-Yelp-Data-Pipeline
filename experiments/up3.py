#gcs_to_bq.py
import os
from datetime import datetime
from airflow import models
from airflow.contrib.operators.gcs_to_bq import GoogleCloudStorageToBigQueryOperator
from airflow.contrib.operators.bigquery_operator import BigQueryCreateEmptyTableOperator

GCS_BUCKET = os.environ.get("GCP_GCS_BUCKET", "<YOUR_BUCKET_NAME>")    # Update your bucket name where data is sitting
project_id = '<YOUR_PROJECT_ID>'    # Update Your project ID
dwh_dataset = '<YOUR_DATASET>'      # Update the Dataset

with models.DAG(
    'event-trigger-pipeline',
          start_date=datetime.now(),
          schedule_interval="0 0 * * *",     # You can set this up accordingly
          catchup=False,
) as dag:
    
    load_data = GoogleCloudStorageToBigQueryOperator(
    task_id = 'data_loading',
    bucket = GCS_BUCKET,
    source_objects = ['source-file.csv'],       # Update your .csv name here
    destination_project_dataset_table = '<YOUR_DATASET>.<YOUR_TABLE>',
    write_disposition='WRITE_TRUNCATE',
    source_format = 'csv',
    skip_leading_rows = 1,               # This will avoid loading schema in BQ table
    autodetect = True,                   # This will autodetect the schema from .csv file
    
)
    create_table_task = BigQueryCreateEmptyTableOperator(
    task_id='create_empty_table',
    project_id=project_id,
    dataset_id='<YOUR_DATASET>',
    table_id='<YOUR_TABLE_NAME>',     # Update the desired table name
)
create_table_task >> load_data