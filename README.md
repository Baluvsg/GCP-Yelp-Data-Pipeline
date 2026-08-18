# GCP Yelp Data Pipeline

A data engineering pipeline built on Google Cloud Platform that simulates
streaming ingestion of the Yelp Open Dataset, lands it in BigQuery, and
serves three simple business use cases: a geo-map of business locations, an
automated recurring emailed report, and ad-hoc analytical SQL queries.

This was originally built as my contribution to a 3-person team project for
a graduate Data Engineering course. The pipeline implementation in this
repository — the Pub/Sub publisher/subscriber code, the Airflow DAGs, the
BigQuery schema and queries, the Looker Studio dashboard, and the Apps
Script reporting automation — is my own work. It is a student-level
implementation: functional and genuinely deployed on GCP, not
production-hardened. See [CHANGES.md](CHANGES.md) for exactly what was
cleaned up before publishing and why.

## Overview

The pipeline reads a static CSV export of the Yelp Open Dataset and
publishes it row-by-row to a Pub/Sub topic to simulate a live stream. A
subscriber picks up each message and appends it to a CSV file in Google
Cloud Storage. From there, an Airflow DAG loads the data into BigQuery,
where it's queried directly and visualized in Looker Studio. A separate
Apps Script automation refreshes a Google Sheet from BigQuery and emails it
as a PDF report on a schedule.

## Problem

Businesses working with a large public dataset (here, Yelp's) need a
repeatable way to get it from raw files into a queryable warehouse, plus a
way to surface insights (a map, a report) without manual work each time.

## Objective

Build and actually deploy a working GCP pipeline — not just a diagram —
that ingests data, loads it into BigQuery, and produces two automated
outputs (a geo-map and a scheduled email report) plus supports ad-hoc SQL
analysis.

## Approach

Streaming was **simulated**, not real: the source data is a static CSV, and
Pub/Sub is used to push it through message-by-message rather than loading
it in bulk, as a way to practice the streaming-shaped tooling (Pub/Sub →
GCS → BigQuery) on data that's actually static. This is explicitly a
simulation, and the README doesn't claim otherwise.

Two BigQuery analyses were written against the loaded data (see
[`sql/business_queries.sql`](sql/business_queries.sql)):

1. What combination of attributes and characteristics is most common among
   top-rated businesses in major categories?
2. Which city/category combinations look oversaturated (many businesses,
   low ratings) versus underserved opportunities (few businesses, high
   ratings)?

## Architecture / Workflow

```
Yelp CSV → Pub/Sub (publisher) → Pub/Sub (subscriber) → GCS → BigQuery → Looker Studio (geomap)
                                                                    ↓
                                                    Google Sheets + Apps Script → automated email (every 4h)
```

![Architecture diagram](docs/images/architecture.png)

Orchestration for the GCS→BigQuery and Pub/Sub→GCS steps runs as Apache
Airflow DAGs (via Cloud Composer). Below is a screenshot of the actual DAG
run history from the deployed environment:

![Airflow DAG run history](docs/images/airflow-dag-runs.png)

And the resulting Looker Studio geomap of business locations:

![Looker Studio geomap](docs/images/looker-geomap.png)

## Technologies Used

- Python (`google-cloud-pubsub`, `google-cloud-storage`)
- Google Cloud Pub/Sub
- Google Cloud Storage
- Google BigQuery
- Apache Airflow / Cloud Composer
- Looker Studio
- Google Apps Script + the "BigQuery Downloader for Sheets" add-on

**Not used** despite appearing in the original project report's "Related
Work" section: Prefect, Terraform, Docker, dbt, Dataproc, Cloud Run/Build,
the Yelp Fusion API. Those describe *other people's* projects that were
reviewed as background research, not this implementation.

## Project Structure

```
.
├── src/
│   ├── publisher.ipynb     Pub/Sub publisher — reads the Yelp CSV, publishes each row
│   └── subscriber.py       Pub/Sub subscriber — writes incoming messages to GCS
├── dags/
│   ├── pubsub_to_gcs_dag.py       Airflow DAG version of the subscriber
│   └── gcs_to_bigquery_dag.py     Airflow DAG: loads the GCS file into BigQuery
├── sql/
│   └── business_queries.sql       The two BigQuery business-question queries
├── docs/
│   ├── apps_script_send_report.gs Automated email-report script (Google Apps Script)
│   └── images/                    Architecture diagram + screenshots used in this README
├── data/
│   └── README.md                  How to obtain the Yelp Open Dataset (not included here)
├── experiments/                   Earlier drafts, kept for transparency — see experiments/README.md
├── requirements.txt
└── CHANGES.md                     Exactly what was changed while cleaning this up, and why
```

## Installation

```bash
git clone <this-repo-url>
cd gcp-yelp-data-pipeline
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

### Requirements

- Python 3.10+ (developed with Python 3.12)
- A Google Cloud project with the Pub/Sub, Cloud Storage, and BigQuery APIs
  enabled, and `gcloud auth application-default login` configured locally
  (or a service account key referenced via
  `GOOGLE_APPLICATION_CREDENTIALS` — never commit this file)
- A Pub/Sub topic and subscription
- A GCS bucket
- A BigQuery dataset
- To run the DAGs: Apache Airflow (locally) or Cloud Composer, plus the
  `apache-airflow-providers-google` package
- Looker Studio and Google Apps Script are configured through their web
  UIs, not from this repo

## Usage

1. Download the Yelp Open Dataset business data (see
   [`data/README.md`](data/README.md)) and set `YELP_CSV_PATH`.
2. Set environment variables for your own GCP project:
   ```bash
   export GCP_PROJECT_ID=your-gcp-project-id
   export PUBSUB_TOPIC_ID=yelp-stream
   export PUBSUB_SUBSCRIPTION_ID=yelp-stream-sub
   export GCS_BUCKET_NAME=your-gcs-bucket-name
   export GCS_FILE_PATH=yelp_business_data.csv
   ```
3. Run the subscriber first, so it's listening before you publish:
   ```bash
   python src/subscriber.py
   ```
4. In a separate session, run `src/publisher.ipynb` (Jupyter) to publish
   the CSV rows to Pub/Sub.
5. Load the resulting GCS file into BigQuery — either run
   `dags/gcs_to_bigquery_dag.py` under Airflow/Cloud Composer, or load it
   manually via `bq load`.
6. Run the queries in `sql/business_queries.sql` against your BigQuery
   table (replace `your_dataset.your_table` with your actual table).
7. Connect Looker Studio to the BigQuery table for the geomap, and set up
   the Apps Script in `docs/apps_script_send_report.gs` on a Google Sheet
   fed by BigQuery, with a time-driven trigger, for the automated report.

## Dataset

See [`data/README.md`](data/README.md). In short: this project uses the
public Yelp Open Dataset (business subset), which is not redistributed
here — you download it directly from Yelp under their dataset license.

## Results

- The pipeline was deployed and run on GCP; `docs/images/airflow-dag-runs.png`
  shows real Airflow DAG run history (Dec 2023–Apr 2024) and
  `docs/images/looker-geomap.png` shows the resulting geo-map.
- No formal performance benchmarks (throughput, latency, cost) were
  measured — this was a functional/engineering exercise, not a
  performance study, and no such numbers are claimed here.
- The two SQL analyses in `sql/business_queries.sql` ran successfully
  against the loaded BigQuery table; their output is business-insight
  query results, not a model or a metric to report.

## Limitations

- The "streaming" is simulated from a static CSV, not a real live source.
- `write_to_gcs()` in the subscriber re-downloads and re-uploads the entire
  output CSV on every incoming message — inefficient for large volumes
  (see `src/subscriber.py`'s docstring and `CHANGES.md`).
- No automated tests.
- No config file — configuration is via environment variables with
  in-code placeholder defaults.
- The Airflow DAGs assume a Cloud Composer-style managed environment; they
  are not set up to run in a portable local `docker-compose` Airflow stack
  out of the box.
- Several early draft scripts (see `experiments/`) are incomplete or were
  abandoned partway through development — kept for transparency, not as
  working code.

## Possible Improvements

See the end of this README's companion audit for a fuller list; in short,
the biggest opportunities are: fixing the O(n²) GCS write pattern, adding a
config file instead of environment-variable placeholders, containerizing
the Airflow setup for local reproducibility, and adding basic tests around
the transform logic.

## Author

**Bala Gurram** — M.S. Applied Data Science and Analytics.
Background in Data Science, Machine Learning, NLP, Python, and data
engineering.
