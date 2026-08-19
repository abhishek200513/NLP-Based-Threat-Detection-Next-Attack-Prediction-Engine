"""
Pipeline script to ingest 200-500 articles across conflict keywords from GDELT & Google News RSS,
extract clean text content using Trafilatura, and save as CSV and JSON.
"""

import os
import json
import logging
import pandas as pd
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed

from src.ingestion.gdelt_collector import GDELTCollector
from src.ingestion.news_collector import NewsCollector
from src.preprocessing.text_cleaner import extract_article_from_url

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

import time

KEYWORDS = [
    "armed conflict",
    "protest OR riot",
    "cyberattack",
    "military airstrike",
    "explosion OR bombing",
    "military tension",
    "civil unrest",
    "terrorist attack",
    "border conflict",
    "hostage crisis",
    "missile attack",
    "rebellion insurgent"
]

def fetch_and_extract_url(row: dict) -> dict:
    url = row.get("url") or row.get("link")
    if url and not row.get("text"):
        extracted = extract_article_from_url(url)
        if extracted.get("text"):
            row["text"] = extracted["text"]
            row["extraction_engine"] = extracted.get("engine_used", "trafilatura")
    return row

def run_ingestion(target_count: int = 400, output_dir: str = "data/raw"):
    logger.info("Starting ingestion pipeline...")
    all_articles = []
    
    # 1. Fetch from GDELT
    gdelt = GDELTCollector()
    for kw in KEYWORDS:
        logger.info(f"Fetching GDELT articles for keyword: '{kw}'")
        df_gdelt = gdelt.fetch_events(query=kw, max_records=100)
        if not df_gdelt.empty:
            for _, row in df_gdelt.iterrows():
                all_articles.append({
                    "title": row.get("title", ""),
                    "url": row.get("url", ""),
                    "published": row.get("seendate", ""),
                    "source": row.get("domain", "GDELT"),
                    "query_keyword": kw,
                    "source_dataset": "GDELT",
                    "text": "",
                    "extraction_engine": ""
                })
        time.sleep(1.5)  # Rate limit courtesy delay
    
    # 2. Fetch from RSS Feeds
    for kw in KEYWORDS:
        rss_url = f"https://news.google.com/rss/search?q={kw.replace(' ', '+')}&hl=en-US&gl=US&ceid=US:en"
        logger.info(f"Fetching RSS articles for keyword: '{kw}'")
        collector = NewsCollector(rss_urls=[rss_url])
        df_rss = collector.fetch_rss_articles(max_articles=50, extract_full_text=False)
        if not df_rss.empty:
            for _, row in df_rss.iterrows():
                all_articles.append({
                    "title": row.get("title", ""),
                    "url": row.get("url", ""),
                    "published": row.get("published", ""),
                    "source": "Google News RSS",
                    "query_keyword": kw,
                    "source_dataset": "RSS",
                    "text": row.get("summary", ""),
                    "extraction_engine": "rss_summary"
                })
        time.sleep(0.5)

    df = pd.DataFrame(all_articles)
    logger.info(f"Total raw items collected before deduplication: {len(df)}")
    
    # Deduplicate by URL and Title
    df = df.drop_duplicates(subset=["url"]).drop_duplicates(subset=["title"])
    logger.info(f"Unique articles after deduplication: {len(df)}")

    # Limit to target count
    if len(df) > target_count:
        df = df.head(target_count)

    # Convert to dictionary list for full text extraction
    records = df.to_dict(orient="records")

    logger.info(f"Running Trafilatura extraction on {len(records)} articles...")
    extracted_records = []
    
    # Parallel extraction for fast execution
    with ThreadPoolExecutor(max_workers=10) as executor:
        futures = [executor.submit(fetch_and_extract_url, rec) for rec in records]
        for future in as_completed(futures):
            try:
                rec = future.result()
                extracted_records.append(rec)
            except Exception as e:
                logger.warning(f"Failed extracting article: {e}")

    final_df = pd.DataFrame(extracted_records)

    # Save outputs
    out_path = Path(output_dir)
    out_path.mkdir(parents=True, exist_ok=True)

    csv_file = out_path / "conflict_articles.csv"
    json_file = out_path / "conflict_articles.json"

    final_df.to_csv(csv_file, index=False, encoding="utf-8")
    with open(json_file, "w", encoding="utf-8") as f:
        json.dump(extracted_records, f, indent=2, ensure_ascii=False)

    logger.info(f"SUCCESS: Saved {len(final_df)} articles to:")
    logger.info(f"  - CSV:  {csv_file}")
    logger.info(f"  - JSON: {json_file}")
    return final_df

if __name__ == "__main__":
    run_ingestion(target_count=300)
