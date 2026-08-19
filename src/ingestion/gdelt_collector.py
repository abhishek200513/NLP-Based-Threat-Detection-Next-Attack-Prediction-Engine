"""
GDELT Project Data Ingestion Module.
Ingests global event datasets via GDELT 2.0 DOC API updated every 15 minutes.
"""

import logging
import requests
import pandas as pd

logger = logging.getLogger(__name__)

class GDELTCollector:
    def __init__(self, query: str = "conflict OR protest OR attack"):
        self.query = query
        self.api_url = "https://api.gdeltproject.org/api/v2/doc/doc"

    def fetch_events(self, query: str = None, max_records: int = 250) -> pd.DataFrame:
        """Fetch latest GDELT articles matching query via GDELT DOC API."""
        target_query = query or self.query
        params = {
            "query": target_query,
            "mode": "artlist",
            "maxrecords": min(max_records, 250),
            "format": "json"
        }
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) ThreatDetectionPipeline/1.0"
        }
        
        try:
            response = requests.get(self.api_url, params=params, headers=headers, timeout=15)
            if response.status_code == 200:
                data = response.json()
                articles = data.get("articles", [])
                if articles:
                    df = pd.DataFrame(articles)
                    df["query_keyword"] = target_query
                    df["source_dataset"] = "GDELT"
                    return df
            else:
                logger.warning(f"GDELT API returned status code {response.status_code}")
        except Exception as e:
            logger.error(f"Error querying GDELT API: {e}")

        return pd.DataFrame()

