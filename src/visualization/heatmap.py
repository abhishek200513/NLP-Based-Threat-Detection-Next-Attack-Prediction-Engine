"""
Threat Heatmap generator combining extracted locations and severity scores.
Exports standalone threat_map.html maps using geopy Nominatim and folium.CircleMarker.
"""

import logging
from pathlib import Path
import pandas as pd
from src.visualization.map_builder import MapBuilder

logger = logging.getLogger(__name__)

class HeatmapGenerator:
    def __init__(self):
        self.builder = MapBuilder()

    def generate_and_save_heatmap(self, input_csv: str = "data/outputs/severity_scored_articles.csv", output_path: str = "threat_map.html") -> pd.DataFrame:
        """
        Loads severity-scored dataset, geocodes via geopy Nominatim, 
        generates Folium CircleMarker threat map, and saves to threat_map.html.
        """
        path = Path(input_csv)
        if not path.exists():
            input_csv = "data/raw/conflict_articles.csv"

        df = pd.read_csv(input_csv)
        geo_df = self.builder.prepare_geo_dataset(df)

        # Build Map
        self.builder.build_threat_map(df, output_path=output_path)
        
        # Also save copy in data/outputs/
        out_copy = Path("data/outputs/threat_heatmap.html")
        out_copy.parent.mkdir(parents=True, exist_ok=True)
        self.builder.build_threat_map(df, output_path=str(out_copy))

        geo_csv = Path("data/outputs/geocoded_threat_events.csv")
        geo_df.to_csv(geo_csv, index=False, encoding="utf-8")

        logger.info(f"SUCCESS: Generated threat map with {len(geo_df)} geocoded locations.")
        logger.info(f"  - Primary Map: {output_path}")
        logger.info(f"  - Outputs Copy: {out_copy}")
        return geo_df

if __name__ == "__main__":
    generator = HeatmapGenerator()
    generator.generate_and_save_heatmap()


