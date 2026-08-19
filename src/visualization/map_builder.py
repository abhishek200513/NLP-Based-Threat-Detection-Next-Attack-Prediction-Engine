"""
Folium and Plotly interactive event mapping builder.
Combines spaCy extracted locations with severity scores to generate threat maps using geopy Nominatim and folium.CircleMarker.
"""

import json
import logging
import pandas as pd
import folium
from folium.plugins import HeatMap
from geopy.geocoders import Nominatim
from geopy.exc import GeocoderTimedOut, GeocoderServiceError

logger = logging.getLogger(__name__)

# Fallback offline dictionary to guarantee instant coordinates without rate limits
OFFLINE_COORDINATE_CACHE = {
    "iran": (32.4279, 53.6880),
    "india": (20.5937, 78.9629),
    "guatemala": (15.7835, -90.2308),
    "ukraine": (48.3794, 31.1656),
    "israel": (31.0461, 34.8516),
    "qatar": (25.3548, 51.1839),
    "russia": (61.5240, 105.3188),
    "us": (37.0902, -95.7129),
    "usa": (37.0902, -95.7129),
    "united states": (37.0902, -95.7129),
    "japan": (36.2048, 138.2529),
    "kuwait": (29.3117, 47.4818),
    "bahrain": (26.0667, 50.5577),
    "los angeles": (34.0522, -118.2437),
    "california": (36.7783, -119.4179),
    "manitoba": (53.7609, -98.8139),
    "eastern ukraine": (48.3794, 37.9656)
}

class MapBuilder:
    def __init__(self):
        self.geolocator = Nominatim(user_agent="threat_project")
        self.cache = dict(OFFLINE_COORDINATE_CACHE)

    def geocode_location(self, loc_name: str) -> tuple:
        """Resolve location string using geopy Nominatim with offline cache fallback."""
        clean_name = str(loc_name).strip().lower()
        if clean_name in self.cache:
            return self.cache[clean_name]

        try:
            loc = self.geolocator.geocode(clean_name, timeout=5)
            if loc:
                coords = (loc.latitude, loc.longitude)
                self.cache[clean_name] = coords
                return coords
        except (GeocoderTimedOut, GeocoderServiceError) as e:
            logger.warning(f"Geopy Nominatim error for '{loc_name}': {e}")
        
        # Partial match fallback
        for key, coords in self.cache.items():
            if key in clean_name or clean_name in key:
                return coords

        return None

    def prepare_geo_dataset(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Extract locations per row, geocode via geopy Nominatim, and attach severity scores.
        """
        geo_rows = []
        for _, row in df.iterrows():
            locs = row.get("extracted_locations", row.get("locations", []))
            if isinstance(locs, str):
                try:
                    locs = json.loads(locs)
                except:
                    locs = []

            score = float(row.get("severity_score", row.get("severity", 1.0)))
            level = str(row.get("severity_level", "Low"))
            title = str(row.get("title", ""))
            query_kw = str(row.get("query_keyword", "General"))

            for loc in locs:
                coords = self.geocode_location(loc)
                if coords:
                    geo_rows.append({
                        "location": loc,
                        "lat": coords[0],
                        "lon": coords[1],
                        "severity": score,
                        "severity_level": level,
                        "title": title,
                        "event_type": query_kw
                    })

        return pd.DataFrame(geo_rows)

    def build_threat_map(self, df: pd.DataFrame, output_path: str = "threat_map.html") -> folium.Map:
        """
        Builds threat map using geopy Nominatim coordinates and folium.CircleMarker
        with radius=severity and color='red' if severity > 6 else 'orange'.
        """
        geo_df = self.prepare_geo_dataset(df)
        
        m = folium.Map(location=[20, 0], zoom_start=2, tiles="cartodbpositron")

        # HeatMap Layer
        if not geo_df.empty:
            heat_data = [[row["lat"], row["lon"], row["severity"]] for _, row in geo_df.iterrows()]
            HeatMap(heat_data, radius=25, blur=15, max_zoom=10).add_to(m)

        for idx, row in geo_df.iterrows():
            lat, lon = row['lat'], row['lon']
            severity = row['severity']
            event_type = row.get('event_type', 'Threat Event')

            folium.CircleMarker(
                location=[lat, lon],
                radius=max(severity * 1.5, 4.0),
                color='red' if severity > 6 else 'orange',
                fill=True,
                fill_color='red' if severity > 6 else 'orange',
                fill_opacity=0.6,
                popup=f"{event_type} — severity {severity} ({row['location'].title()})"
            ).add_to(m)

        m.save(output_path)
        logger.info(f"Threat map saved to {output_path}")
        return m


