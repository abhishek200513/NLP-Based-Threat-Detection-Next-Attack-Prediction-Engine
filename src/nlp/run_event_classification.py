"""
Execution script to run Zero-Shot event classification across ingested articles.
"""

import logging
import pandas as pd
from pathlib import Path
from src.nlp.event_classifier import EventClassifier

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

def run_classification(input_csv: str = "data/outputs/severity_scored_articles.csv", output_dir: str = "data/outputs"):
    path = Path(input_csv)
    if not path.exists():
        input_csv = "data/raw/conflict_articles.csv"

    logger.info(f"Loading dataset from {input_csv}...")
    df = pd.read_csv(input_csv)

    classifier = EventClassifier()
    classified_df = classifier.classify_dataframe(df, text_column="title")

    out_path = Path(output_dir)
    out_path.mkdir(parents=True, exist_ok=True)

    out_csv = out_path / "event_classified_articles.csv"
    classified_df.to_csv(out_csv, index=False, encoding="utf-8")

    logger.info("=== Zero-Shot Event Classification Distribution ===")
    logger.info(f"\n{classified_df['event_type'].value_counts().to_string()}")

    logger.info(f"SUCCESS: Saved classified dataset ({len(classified_df)} articles) to:\n  - CSV: {out_csv}")
    return classified_df

if __name__ == "__main__":
    run_classification()
