"""
Main orchestrator for the Customer 360 Analytics pipeline.

Runs: extract -> transform -> load

Usage:
    # Save results locally (no BigQuery needed)
    python main.py --input ../data

    # Load into BigQuery
    python main.py --input ../data --project YOUR_GCP_PROJECT
"""

import argparse
import logging

from extract import extract
from load import load
from transform import transform

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)


def run_pipeline(input_dir: str, project_id: str = None, dataset_id: str = "customer360_dw") -> dict:
    """Run the full pipeline and return the resulting tables."""
    logger.info("=== Starting Customer 360 Analytics Pipeline ===")

    raw = extract(input_dir)
    tables = transform(raw)
    load(tables, project_id=project_id, dataset_id=dataset_id)

    logger.info("=== Pipeline complete ===")
    return tables


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Customer 360 Analytics Pipeline")
    parser.add_argument("--input", default="../data", help="Directory with source CSV files")
    parser.add_argument("--project", default=None, help="GCP project ID (omit to save locally)")
    parser.add_argument("--dataset", default="customer360_dw", help="BigQuery dataset name")
    args = parser.parse_args()

    run_pipeline(args.input, args.project, args.dataset)
