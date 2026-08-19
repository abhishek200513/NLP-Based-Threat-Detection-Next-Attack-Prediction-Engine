"""
Explainable Rule-Based Heuristic Severity Scorer.
Computes a threat severity score (1.0 to 10.0) based on casualty mentions,
kinetic weaponry keywords, escalation terms, and entity context.
"""

import re
import logging

logger = logging.getLogger(__name__)

# Heuristic Rule Weights & Lexicons
FATALITY_KEYWORDS = ["killed", "dead", "fatalities", "deaths", "slain", "massacre", "body count", "casualty"]
INJURY_KEYWORDS = ["injured", "wounded", "hospitalized", "casualties", "maimed"]
KINETIC_WEAPONS = ["airstrike", "missile", "bombing", "explosion", "artillery", "rocket", "drone strike", "nuclear", "chemical weapon", "shelling"]
CYBER_THREATS = ["cyberattack", "ransomware", "blackout", "power grid", "infrastructure hack", "data breach", "malware"]
PROTEST_CLASH = ["protest", "riot", "clash", "tear gas", "demonstration", "unrest", "strike", "blockade"]
ESCALATION_TERMS = ["state of emergency", "declared war", "retaliation", "full-scale", "evacuation", "ultimatum", "mobilization", "military readiness"]

class SeverityScorer:
    def calculate_severity(self, title: str, text: str = "") -> dict:
        """
        Calculates a defensible, explainable severity score from 1.0 to 10.0.
        Returns score, severity level label, and explicit list of matched rules/reasons.
        """
        combined_text = f"{title or ''} {text or ''}".lower()
        
        score = 1.0
        reasons = []

        # 1. Casualty & Fatality Detection
        has_fatality = any(kw in combined_text for kw in FATALITY_KEYWORDS)
        if has_fatality:
            score += 3.0
            reasons.append("Fatality/Death keywords detected (+3.0)")

        has_injury = any(kw in combined_text for kw in INJURY_KEYWORDS)
        if has_injury and not has_fatality:
            score += 1.5
            reasons.append("Injury/Casualty keywords detected (+1.5)")

        # Regex for casualty count numbers (e.g., "12 killed", "50 injured")
        counts = re.findall(r'\b(\d+)\s+(?:killed|dead|fatalities|deaths|injured|wounded)\b', combined_text)
        if counts:
            num_casualties = max([int(c) for c in counts])
            if num_casualties >= 50:
                score += 2.5
                reasons.append(f"High casualty count reported ({num_casualties}+) (+2.5)")
            elif num_casualties > 0:
                score += 1.5
                reasons.append(f"Casualty count reported ({num_casualties}) (+1.5)")

        # 2. Kinetic Weaponry & Heavy Strikes
        matched_weapons = [kw for kw in KINETIC_WEAPONS if kw in combined_text]
        if matched_weapons:
            score += 2.5
            reasons.append(f"Kinetic strike/weaponry ({', '.join(matched_weapons)}) (+2.5)")

        # 3. Cyber Threat / Critical Infrastructure
        matched_cyber = [kw for kw in CYBER_THREATS if kw in combined_text]
        if matched_cyber:
            score += 1.5
            reasons.append(f"Cyber/Infrastructure threat ({', '.join(matched_cyber)}) (+1.5)")

        # 4. Civil Unrest / Protests
        matched_protest = [kw for kw in PROTEST_CLASH if kw in combined_text]
        if matched_protest and not matched_weapons:
            score += 1.0
            reasons.append(f"Civil unrest / clash ({', '.join(matched_protest)}) (+1.0)")

        # 5. Escalation & State Conflict Indicators
        matched_escalation = [kw for kw in ESCALATION_TERMS if kw in combined_text]
        if matched_escalation:
            score += 1.5
            reasons.append(f"Escalation indicator ({', '.join(matched_escalation)}) (+1.5)")

        # Cap score between 1.0 and 10.0
        final_score = round(min(max(score, 1.0), 10.0), 1)

        # Categorize Severity Level
        if final_score >= 7.6:
            level = "Critical"
        elif final_score >= 5.6:
            level = "High"
        elif final_score >= 3.1:
            level = "Medium"
        else:
            level = "Low"

        if not reasons:
            reasons.append("Baseline threat monitoring score (+1.0)")

        return {
            "score": final_score,
            "level": level,
            "reasons": reasons
        }

    def score_dataframe(self, df, title_col: str = "title", text_col: str = "text"):
        """Calculate severity scores for an entire DataFrame."""
        df = df.copy()
        scores = []
        levels = []
        reasons_list = []

        for _, row in df.iterrows():
            t = str(row.get(title_col, ""))
            b = str(row.get(text_col, ""))
            res = self.calculate_severity(title=t, text=b)
            scores.append(res["score"])
            levels.append(res["level"])
            reasons_list.append("; ".join(res["reasons"]))

        df["severity_score"] = scores
        df["severity_level"] = levels
        df["severity_reasons"] = reasons_list
        return df

