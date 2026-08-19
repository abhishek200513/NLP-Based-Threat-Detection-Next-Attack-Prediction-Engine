"""
Execution script for rule-based heuristic severity scoring across ingested conflict articles.
"""

import logging
import pandas as pd
from pathlib import Path

from src.nlp.severity_scorer import SeverityScorer

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

def run_severity_analysis(input_csv: str = "data/outputs/ner_processed_articles.csv", output_dir: str = "data/outputs"):
    if not Path(input_csv).exists():
        input_csv = "data/raw/conflict_articles.csv"
        
    logger.info(f"Loading dataset from: {input_csv}")
    df = pd.read_csv(input_csv)
    
    scorer = SeverityScorer()
    scored_df = scorer.score_dataframe(df)

    out_path = Path(output_dir)
    out_path.mkdir(parents=True, exist_ok=True)
    out_csv = out_path / "severity_scored_articles.csv"

    scored_df.to_csv(out_csv, index=False, encoding="utf-8")

    logger.info("=== Severity Score Level Distribution ===")
    logger.info(f"\n{scored_df['severity_level'].value_counts().to_string()}")

    logger.info(f"SUCCESS: Saved severity-scored dataset ({len(scored_df)} articles) to:\n  - CSV: {out_csv}")
    return scored_df

if __name__ == "__main__":
    run_severity_analysis()
