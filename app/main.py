"""
Streamlit Web Application: NLP-Based Threat Detection & Next Attack Prediction Engine.
"""

import os
import json
import pandas as pd
import plotly.express as px
import streamlit as st

from src.nlp.predictive_threat_engine import PredictiveThreatEngine

st.set_page_config(page_title="Threat Predictor & Detection Platform", page_icon="🛡️", layout="wide")

st.title("🛡️ Predictive Threat Intelligence & Attack Forecaster")
st.markdown("Real-time open-source news ingestion, spaCy NER, zero-shot event classification, severity scoring, and **Next Attack Location Forecasting**.")

DATA_FILE = "data/raw/conflict_articles.csv"

@st.cache_data
def load_raw_data():
    if os.path.exists(DATA_FILE):
        return pd.read_csv(DATA_FILE)
    return pd.DataFrame()

df_raw = load_raw_data()

# Navigation Tabs
tab_predict, tab_map, tab_nlp, tab_raw = st.tabs([
    "🎯 Predict Next Attack Hotspots",
    "🌍 Spatial Threat Heatmap",
    "⚡ Severity & NER Intelligence",
    "📰 Ingested Dataset Explorer"
])

# ==========================================
# TAB 1: PREDICT NEXT ATTACK HOTSPOTS
# ==========================================
with tab_predict:
    st.header("🎯 Spatio-Temporal Attack Location Predictor")
    st.markdown("Forecasting high-risk target locations and predicted attack windows based on entity mention velocity, escalation keywords, and historical severity clusters.")

    engine = PredictiveThreatEngine()
    pred_df = engine.predict_next_attack_zones()

    if not pred_df.empty:
        top_risk = pred_df.iloc[0]

        # Critical Top Alert
        st.error(f"🚨 **HIGHEST RISK TARGET ZONE DETECTED:** **{top_risk['target_zone']}** — Risk Score: **{top_risk['risk_probability_pct']}%** | Predicted Window: **{top_risk['predicted_window']}**")

        # Key Predictive Metrics
        pcol1, pcol2, pcol3, pcol4 = st.columns(4)
        pcol1.metric("Highest Risk Zone", top_risk['target_zone'])
        pcol2.metric("Predicted Attack Likelihood", f"{top_risk['risk_probability_pct']}%")
        pcol3.metric("Predicted Time Window", top_risk['predicted_window'])
        pcol4.metric("Predicted Threat Type", top_risk['predicted_attack_type'])

        st.divider()

        st.subheader("🔥 Ranked Next Attack Probability Hotspots")
        
        # Interactive Risk Heatmap Scatter Mapbox / Scattergeo
        fig_scatter = px.scatter_geo(
            pred_df,
            lat="lat",
            lon="lon",
            color="risk_probability_pct",
            size="risk_probability_pct",
            hover_name="target_zone",
            hover_data={"risk_probability_pct": True, "predicted_window": True, "predicted_attack_type": True, "threat_level": True},
            color_continuous_scale="Reds",
            projection="natural earth",
            title="Global Predicted Attack Probability & High-Risk Zones"
        )
        fig_scatter.update_layout(height=450, margin={"r":0,"t":40,"l":0,"b":0})
        st.plotly_chart(fig_scatter, use_container_width=True)

        st.subheader("📊 High-Risk Prediction Ranking Table")
        st.dataframe(
            pred_df[["target_zone", "risk_probability_pct", "threat_level", "predicted_window", "predicted_attack_type", "region", "primary_driver"]],
            use_container_width=True
        )

        st.divider()

        # Interactive Risk Simulator
        st.subheader("🔮 Custom Threat Prediction & Escalation Simulator")
        sim_col1, sim_col2 = st.columns([1, 1])

        with sim_col1:
            target_location = st.selectbox("Select Target Region", ["Iran / Strait of Hormuz", "Eastern Ukraine", "Israel & Gaza", "Los Angeles / US Infrastructure", "Taiwan Strait", "Red Sea Corridor", "South China Sea"])
            threat_type = st.selectbox("Select Threat Vector", [
                "Kinetic Airstrike / Missile",
                "Cyberattack on Critical Infrastructure",
                "Explosive Bombing Attack",
                "Civil Unrest / Riot",
                "Diplomatic / Trade Dispute"
            ])
            escalation_val = st.slider("Observed Escalation Index (1 - 10)", min_value=1, max_value=10, value=7)

        with sim_col2:
            st.markdown("#### ⚡ Simulation Result")
            sim_res = engine.simulate_custom_prediction(target_location, threat_type, escalation_val)
            
            st.metric("Predicted Risk Index", f"{sim_res['predicted_risk_score']}%", delta=sim_res['prediction_status'])
            st.info(f"**Predicted Attack Window:** {sim_res['predicted_window']}")
            st.warning(f"**Recommended Readiness:** {sim_res['recommended_action']}")

# ==========================================
# TAB 2: SPATIAL THREAT HEATMAP
# ==========================================
with tab_map:
    st.header("🌍 Spatial Threat Severity Heatmap (Location + Severity)")
    st.caption("Combines spaCy extracted locations with heuristic severity scores using geopy Nominatim coordinates.")

    GEO_CSV = "data/outputs/geocoded_threat_events.csv"
    HTML_MAP = "threat_map.html"

    if os.path.exists(HTML_MAP):
        with open(HTML_MAP, "r", encoding="utf-8") as f:
            map_html = f.read()
        st.components.v1.html(map_html, height=520, scrolling=False)
    elif os.path.exists("data/outputs/threat_heatmap.html"):
        with open("data/outputs/threat_heatmap.html", "r", encoding="utf-8") as f:
            map_html = f.read()
        st.components.v1.html(map_html, height=520, scrolling=False)
    else:
        st.info("Run `python -m src.visualization.heatmap` to render threat map.")

    if os.path.exists(GEO_CSV):
        geo_df = pd.read_csv(GEO_CSV)
        with st.expander("📍 View Geocoded Threat Event Locations"):
            st.dataframe(geo_df, use_container_width=True)

# ==========================================
# TAB 3: SEVERITY & NER INTELLIGENCE
# ==========================================
with tab_nlp:
    st.header("⚡ Severity Scoring & Entity Intelligence")

    scol1, scol2 = st.columns(2)

    with scol1:
        st.subheader("📍 Most Mentioned Locations (spaCy GPE/LOC)")
        NER_FILE = "data/outputs/ner_processed_articles.csv"
        if os.path.exists(NER_FILE):
            ner_df = pd.read_csv(NER_FILE)
            loc_counts = {}
            for item in ner_df["extracted_locations"].dropna():
                try:
                    locs = json.loads(item) if isinstance(item, str) else item
                    for l in locs:
                        if len(l) > 1 and not l.isdigit():
                            loc_counts[l] = loc_counts.get(l, 0) + 1
                except:
                    pass
            if loc_counts:
                top_loc_df = pd.DataFrame(sorted(loc_counts.items(), key=lambda x: x[1], reverse=True)[:10], columns=["Location", "Mentions"])
                fig_loc = px.bar(top_loc_df, x="Mentions", y="Location", orientation="h", color="Mentions", color_continuous_scale="Reds", title="Top Mentioned Conflict Locations")
                fig_loc.update_layout(yaxis={"categoryorder": "total ascending"})
                st.plotly_chart(fig_loc, use_container_width=True)

    with scol2:
        st.subheader("⚡ Explainable Severity Distribution")
        SEVERITY_FILE = "data/outputs/severity_scored_articles.csv"
        if os.path.exists(SEVERITY_FILE):
            sev_df = pd.read_csv(SEVERITY_FILE)
            color_map = {"Critical": "#d9534f", "High": "#f0ad4e", "Medium": "#5bc0de", "Low": "#5cb85c"}
            sev_counts = sev_df["severity_level"].value_counts().reset_index()
            sev_counts.columns = ["Severity Level", "Count"]
            fig_pie = px.pie(sev_counts, names="Severity Level", values="Count", color="Severity Level", color_discrete_map=color_map, hole=0.4)
            st.plotly_chart(fig_pie, use_container_width=True)

    st.subheader("🤖 Zero-Shot Event Classification")
    EVENT_FILE = "data/outputs/event_classified_articles.csv"
    if os.path.exists(EVENT_FILE):
        event_df = pd.read_csv(EVENT_FILE)
        evt_counts = event_df["event_type"].value_counts().reset_index()
        evt_counts.columns = ["Event Type", "Count"]
        fig_evt = px.bar(evt_counts, x="Count", y="Event Type", orientation="h", color="Count", color_continuous_scale="Viridis", text="Count", title="Zero-Shot Event Classification Breakdown")
        fig_evt.update_layout(yaxis={"categoryorder": "total ascending"})
        st.plotly_chart(fig_evt, use_container_width=True)

# ==========================================
# TAB 4: INGESTED DATASET EXPLORER
# ==========================================
with tab_raw:
    st.header("📰 Ingested Articles & Clean Text Reader")
    if not df_raw.empty:
        st.dataframe(df_raw[["title", "query_keyword", "source_dataset", "published", "url"]], use_container_width=True)

        selected_title = st.selectbox("Select an Article to View Clean Extracted Content", df_raw["title"].unique())
        if selected_title:
            article_row = df_raw[df_raw["title"] == selected_title].iloc[0]
            st.markdown(f"### {article_row['title']}")
            st.caption(f"**Source:** {article_row['source']} | **Keyword:** {article_row['query_keyword']}")
            st.write(f"[Original Article Link]({article_row['url']})")
            st.text_area("Extracted Body Text", article_row.get("text", "No text available"), height=250)
    else:
        st.warning("No ingested dataset found. Run `python -m src.ingestion.run_ingestion` to collect articles.")
