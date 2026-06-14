"""
Load step of the Customer 360 Analytics pipeline.

Loads the output tables into BigQuery. If no GCP project is supplied (or the
BigQuery load fails), tables are written locally as CSV files instead --
useful for developing and testing the pipeline before BigQuery is set up.
"""

import logging
import os

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

DATASET_ID = "customer360_dw"


def load_to_local(tables: dict, output_dir: str = "../data/processed") -> None:
    """Save output tables locally as CSV files."""
    os.makedirs(output_dir, exist_ok=True)
    for name, df in tables.items():
        path = os.path.join(output_dir, f"{name}.csv")
        df.to_csv(path, index=False)
        logger.info("Saved %s -> %s (%s rows)", name, path, f"{len(df):,}")


def load_to_bigquery(tables: dict, project_id: str, dataset_id: str = DATASET_ID) -> None:
    """
    Load output tables into BigQuery.

    Requires GCP credentials to be available, e.g. via:
        export GOOGLE_APPLICATION_CREDENTIALS="/path/to/service-account.json"
    """
    from google.cloud import bigquery

    client = bigquery.Client(project=project_id)

    dataset_ref = bigquery.DatasetReference(project_id, dataset_id)
    try:
        client.get_dataset(dataset_ref)
    except Exception:
        logger.info("Dataset %s not found, creating it...", dataset_id)
        client.create_dataset(bigquery.Dataset(dataset_ref))

    for name, df in tables.items():
        table_id = f"{project_id}.{dataset_id}.{name}"
        job_config = bigquery.LoadJobConfig(write_disposition="WRITE_TRUNCATE")
        job = client.load_table_from_dataframe(df, table_id, job_config=job_config)
        job.result()
        logger.info("Loaded %s rows into %s", f"{len(df):,}", table_id)


def load(
    tables: dict,
    project_id: str = None,
    dataset_id: str = DATASET_ID,
    local_fallback: bool = True,
) -> None:
    """
    Load output tables into BigQuery if `project_id` is provided, otherwise
    (or on failure, if `local_fallback` is True) save them locally.
    """
    if project_id:
        try:
            load_to_bigquery(tables, project_id, dataset_id)
            return
        except Exception as exc:
            logger.warning("BigQuery load failed: %s", exc)
            if not local_fallback:
                raise

    logger.info("No BigQuery project configured -- saving tables locally")
    load_to_local(tables)
