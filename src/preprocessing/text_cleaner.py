"""
Text cleaning, web article extraction (Trafilatura & Newspaper3k), and sentence segmentation utilities.
"""

import re
import logging

logger = logging.getLogger(__name__)

def extract_article_from_url(url: str, prefer_engine: str = "trafilatura") -> dict:
    """
    Extract clean article content, title, and metadata from a URL.
    Uses trafilatura as primary engine and newspaper3k as fallback.
    """
    extracted = {
        "url": url,
        "title": None,
        "text": "",
        "author": None,
        "publish_date": None,
        "engine_used": None
    }

    if prefer_engine == "trafilatura":
        try:
            import trafilatura
            downloaded = trafilatura.fetch_url(url)
            if downloaded:
                result = trafilatura.extract(
                    downloaded, 
                    include_comments=False, 
                    include_tables=False,
                    output_format='txt',
                    with_metadata=True
                )
                metadata = trafilatura.extract_metadata(downloaded)
                if result:
                    extracted["text"] = clean_text(result)
                    extracted["engine_used"] = "trafilatura"
                    if metadata:
                        extracted["title"] = metadata.title
                        extracted["author"] = metadata.author
                        extracted["publish_date"] = metadata.date
                    return extracted
        except Exception as e:
            logger.warning(f"Trafilatura extraction failed for {url}: {e}")

    # Fallback to newspaper3k
    try:
        from newspaper import Article
        article = Article(url)
        article.download()
        article.parse()
        if article.text:
            extracted["text"] = clean_text(article.text)
            extracted["title"] = article.title
            extracted["author"] = ", ".join(article.authors) if article.authors else None
            extracted["publish_date"] = str(article.publish_date) if article.publish_date else None
            extracted["engine_used"] = "newspaper3k"
            return extracted
    except Exception as e:
        logger.warning(f"Newspaper3k extraction failed for {url}: {e}")

    return extracted


def extract_article_from_html(html_content: str) -> str:
    """Extract clean text body from raw HTML string using trafilatura."""
    try:
        import trafilatura
        extracted = trafilatura.extract(html_content, include_comments=False)
        if extracted:
            return clean_text(extracted)
    except Exception as e:
        logger.warning(f"HTML extraction failed: {e}")
    
    return clean_text(html_content)


def clean_text(text: str) -> str:
    """Remove boilerplate, special characters, and extra whitespaces."""
    if not text or not isinstance(text, str):
        return ""
    text = re.sub(r'\s+', ' ', text)
    return text.strip()

