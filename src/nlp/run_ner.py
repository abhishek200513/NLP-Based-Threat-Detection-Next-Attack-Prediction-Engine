"""
Script to run spaCy NER across titles and full text of ingested conflict articles,
compute location/actor frequency distributions, and output CSV + JSON + interactive charts.
"""

import json
import logging
import pandas as pd
from pathlib import Path
import plotly.express as px

from src.nlp.ner_extractor import NERExtractor

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

def run_ner_analysis(input_csv: str = "data/raw/conflict_articles.csv", output_dir: str = "data/outputs"):
    logger.info(f"Loading dataset from: {input_csv}")
    if not Path(input_csv).exists():
        logger.error(f"File not found: {input_csv}")
        return

    df = pd.read_csv(input_csv)
    logger.info(f"Loaded {len(df)} articles. Running spaCy NER extraction on article titles...")

    ner = NERExtractor()
    processed_df, loc_counts, actor_counts, org_counts = ner.process_dataframe(df, text_column="title")

    # Sort frequency distributions
    top_locations = pd.DataFrame(
        sorted(loc_counts.items(), key=lambda x: x[1], reverse=True),
        columns=["Location", "Mentions"]
    )
    
    top_actors = pd.DataFrame(
        sorted(actor_counts.items(), key=lambda x: x[1], reverse=True),
        columns=["Actor", "Mentions"]
    )

    top_orgs = pd.DataFrame(
        sorted(org_counts.items(), key=lambda x: x[1], reverse=True),
        columns=["Organization", "Mentions"]
    )

    out_path = Path(output_dir)
    out_path.mkdir(parents=True, exist_ok=True)

    # Save outputs
    processed_csv = out_path / "ner_processed_articles.csv"
    locations_json = out_path / "top_locations.json"
    
    # Save stringified lists for CSV compatibility
    save_df = processed_df.copy()
    save_df["extracted_locations"] = save_df["extracted_locations"].apply(json.dumps)
    save_df["extracted_actors"] = save_df["extracted_actors"].apply(json.dumps)
    save_df["extracted_organizations"] = save_df["extracted_organizations"].apply(json.dumps)
    save_df.to_csv(processed_csv, index=False, encoding="utf-8")

    top_locations.to_json(locations_json, orient="records", indent=2)

    logger.info("=== Top 15 Most Mentioned Locations in Titles ===")
    logger.info(f"\n{top_locations.head(15).to_string(index=False)}")

    logger.info("=== Top 10 Most Mentioned Actors ===")
    logger.info(f"\n{top_actors.head(10).to_string(index=False)}")

    logger.info(f"SUCCESS: NER Output saved to:\n  - CSV:  {processed_csv}\n  - JSON: {locations_json}")
    return processed_df, top_locations, top_actors

if __name__ == "__main__":
    run_ner_analysis()
