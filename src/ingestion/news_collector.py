"""
News API & RSS Feed Scraper using Feedparser and Trafilatura / Newspaper3k.
"""

import logging
import feedparser
import pandas as pd
from src.preprocessing.text_cleaner import extract_article_from_url

logger = logging.getLogger(__name__)

class NewsCollector:
    def __init__(self, rss_urls: list = None):
        self.rss_urls = rss_urls or [
            "https://news.google.com/rss/search?q=conflict+OR+protest+OR+attack&hl=en-US&gl=US&ceid=US:en",
            "http://feeds.bbci.co.uk/news/world/rss.xml"
        ]

    def fetch_rss_articles(self, max_articles: int = 15, extract_full_text: bool = True) -> pd.DataFrame:
        """
        Parse RSS feeds and extract full clean article body using Trafilatura/Newspaper3k.
        """
        articles = []
        for url in self.rss_urls:
            try:
                feed = feedparser.parse(url)
                for entry in feed.entries[:max_articles]:
                    link = entry.get("link", "")
                    title = entry.get("title", "")
                    published = entry.get("published", entry.get("updated", ""))
                    summary = entry.get("summary", "")

                    full_text = summary
                    engine_used = "rss_summary"

                    if extract_full_text and link:
                        extracted = extract_article_from_url(link)
                        if extracted.get("text"):
                            full_text = extracted["text"]
                            engine_used = extracted.get("engine_used")

                    articles.append({
                        "title": title,
                        "url": link,
                        "published": published,
                        "summary": summary,
                        "text": full_text,
                        "extraction_engine": engine_used
                    })
            except Exception as e:
                logger.error(f"Error fetching feed {url}: {e}")

        return pd.DataFrame(articles)

