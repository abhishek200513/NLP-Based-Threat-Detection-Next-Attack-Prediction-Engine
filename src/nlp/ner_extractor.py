"""
Named Entity Recognition (NER) module using spaCy.
Extracts actors (PERSON/NORP), organizations (ORG), and geographic locations (GPE/LOC).
"""

import spacy
import logging

logger = logging.getLogger(__name__)

class NERExtractor:
    def __init__(self, model_name: str = "en_core_web_sm"):
        self.model_name = model_name
        try:
            self.nlp = spacy.load(model_name)
        except OSError:
            logger.info(f"Downloading spaCy model '{model_name}'...")
            spacy.cli.download(model_name)
            self.nlp = spacy.load(model_name)

    def extract_entities(self, text: str) -> dict:
        """
        Extract locations (GPE, LOC), actors (PERSON, NORP), and organizations (ORG) from text.
        """
        if not text or not isinstance(text, str):
            return {"locations": [], "actors": [], "organizations": []}

        doc = self.nlp(text)
        locations = set()
        actors = set()
        organizations = set()

        for ent in doc.ents:
            clean_ent = ent.text.strip()
            if len(clean_ent) < 2:
                continue
            
            if ent.label_ in ["GPE", "LOC"]:
                locations.add(clean_ent)
            elif ent.label_ in ["PERSON", "NORP"]:
                actors.add(clean_ent)
            elif ent.label_ == "ORG":
                organizations.add(clean_ent)

        return {
            "locations": sorted(list(locations)),
            "actors": sorted(list(actors)),
            "organizations": sorted(list(organizations))
        }

    def process_dataframe(self, df, text_column: str = "title") -> tuple:
        """
        Process DataFrame text/title column and return extracted entities per row & entity frequency distributions.
        """
        df = df.copy()
        df["extracted_locations"] = [[] for _ in range(len(df))]
        df["extracted_actors"] = [[] for _ in range(len(df))]
        df["extracted_organizations"] = [[] for _ in range(len(df))]

        loc_counts = {}
        actor_counts = {}
        org_counts = {}

        for idx, row in df.iterrows():
            txt = row.get(text_column, "")
            res = self.extract_entities(txt)
            
            df.at[idx, "extracted_locations"] = res["locations"]
            df.at[idx, "extracted_actors"] = res["actors"]
            df.at[idx, "extracted_organizations"] = res["organizations"]

            for loc in res["locations"]:
                loc_counts[loc] = loc_counts.get(loc, 0) + 1
            for act in res["actors"]:
                actor_counts[act] = actor_counts.get(act, 0) + 1
            for org in res["organizations"]:
                org_counts[org] = org_counts.get(org, 0) + 1

        return df, loc_counts, actor_counts, org_counts

