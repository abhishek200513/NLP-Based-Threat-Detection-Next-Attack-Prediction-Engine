"""
Event Type Classifier using HuggingFace Zero-Shot Classification.
Categorizes conflict reports into: Armed Clash, Protest/Unrest, Cyberattack, Bombing, Diplomatic Tension, Military Deployment.
"""

import logging
import pandas as pd

logger = logging.getLogger(__name__)

DEFAULT_CANDIDATE_LABELS = [
    "Cyberattack",
    "Armed Clash",
    "Protest or Civil Unrest",
    "Explosive Bombing Attack",
    "Military Deployment",
    "Diplomatic Tension"
]

class EventClassifier:
    def __init__(self, model_name: str = "valhalla/distilbart-mnli-12-3"):
        self.model_name = model_name
        self.classifier = None
        self._load_model()

    def _load_model(self):
        try:
            from transformers import pipeline
            logger.info(f"Loading HuggingFace zero-shot classification model '{self.model_name}'...")
            self.classifier = pipeline("zero-shot-classification", model=self.model_name)
        except Exception as e:
            logger.warning(f"Could not load HuggingFace model '{self.model_name}': {e}. Using rule-based classifier fallback.")
            self.classifier = None

    def classify_event(self, text: str, candidate_labels: list = None) -> dict:
        """Classify text into event categories using zero-shot classification."""
        labels = candidate_labels or DEFAULT_CANDIDATE_LABELS
        if not text or not isinstance(text, str):
            return {"predicted_category": "Unclassified", "confidence": 0.0}

        if self.classifier:
            try:
                # Truncate text to 512 characters for fast inference
                res = self.classifier(text[:512], candidate_labels=labels)
                return {
                    "predicted_category": res["labels"][0],
                    "confidence": round(res["scores"][0], 3)
                }
            except Exception as e:
                logger.warning(f"Classification failed: {e}")

        # Rule-based fallback keyword matching
        t = text.lower()
        if any(w in t for w in ["cyber", "hack", "data breach", "ransomware", "malware"]):
            return {"predicted_category": "Cyberattack", "confidence": 0.85}
        elif any(w in t for w in ["bomb", "explosion", "blast", "airstrike", "missile"]):
            return {"predicted_category": "Explosive Bombing Attack", "confidence": 0.85}
        elif any(w in t for w in ["protest", "riot", "clash", "rally", "strike"]):
            return {"predicted_category": "Protest or Civil Unrest", "confidence": 0.80}
        elif any(w in t for w in ["killed", "battle", "gunfire", "soldier"]):
            return {"predicted_category": "Armed Clash", "confidence": 0.80}
        elif any(w in t for w in ["troop", "carrier", "defense", "military"]):
            return {"predicted_category": "Military Deployment", "confidence": 0.75}
        else:
            return {"predicted_category": "Diplomatic Tension", "confidence": 0.65}

    def classify_dataframe(self, df: pd.DataFrame, text_column: str = "title") -> pd.DataFrame:
        """Run zero-shot classification across all rows in DataFrame."""
        df = df.copy()
        categories = []
        confidences = []

        for _, row in df.iterrows():
            txt = str(row.get(text_column, ""))
            res = self.classify_event(txt)
            categories.append(res["predicted_category"])
            confidences.append(res["confidence"])

        df["event_type"] = categories
        df["classification_confidence"] = confidences
        return df

