# Project Report: NLP-Based Threat Detection & Next Attack Forecasting System

**Project Title:** NLP-Based Threat Detection & Predictive Attack Location Engine  
**Domain:** Natural Language Processing (NLP), Geo-Spatial Threat Intelligence, Predictive Analytics  
**Frameworks & Libraries:** Python, spaCy, HuggingFace Transformers, Trafilatura, Geopy, Folium, Plotly, Streamlit, Pandas  

---

## Executive Summary

The **NLP-Based Threat Detection System** is an end-to-end intelligence pipeline that ingests open-source news and conflict data (GDELT Project API, Google News RSS feeds), performs clean web article text extraction via **Trafilatura**, extracts locations and key actors using **spaCy Named Entity Recognition (NER)**, categorizes conflict event types using **HuggingFace Zero-Shot Transformers**, computes explainable **Heuristic Severity Scores**, renders **Spatial Density Heatmaps**, and forecasts future attack hotspots using a **Spatio-Temporal Predictive Threat Engine**.

---

## System Architecture

```mermaid
graph TD
    A[GDELT 2.0 API & News RSS Feeds] -->|Raw Articles| B[Data Ingestion Module]
    B -->|URLs| C[Trafilatura / Newspaper3k Extractor]
    C -->|Clean Body Text| D[Text Preprocessing & Normalization]
    D --> E[spaCy NER Engine]
    D --> F[HuggingFace Zero-Shot Event Classifier]
    D --> G[Rule-Based Heuristic Severity Scorer]
    
    E -->|Extracted Locations & Actors| H[Geopy Nominatim Geocoder]
    F -->|Event Categories| I[Predictive Threat Engine]
    G -->|Severity Scores 1-10| I
    H -->|Coordinates Lat/Lon| I
    
    I -->|Attack Probabilities & Hotspots| J[Folium & Plotly Spatial Threat Heatmaps]
    J --> K[Streamlit Interactive Threat Dashboard]
```

---

## Core Pipeline Components & Methodologies

### 1. Data Ingestion & Clean Text Extraction
- **Sources:** Integrated GDELT 2.0 DOC API and Google News RSS feeds across 12 conflict categories (`armed conflict`, `cyberattack`, `military airstrike`, `explosion OR bombing`, `protest OR riot`, `civil unrest`, `terrorist attack`, `border conflict`, `hostage crisis`, `missile attack`, `rebellion insurgent`).
- **Extraction Engine:** Utilizes **Trafilatura** (primary) and **Newspaper3k** (fallback) to remove navigation bars, ads, and boilerplate HTML, extracting clean article body text.

### 2. spaCy Named Entity Recognition (NER)
- **Model:** `en_core_web_sm`
- **Extracted Entity Types:**
  - `GPE` / `LOC`: Geographic locations, countries, cities, regions.
  - `PERSON` / `NORP`: Key actors, individual names, national/political affiliations.
  - `ORG`: Organizations, military bodies, security agencies.
- **Result:** Identified top global conflict hotspots including **Iran**, **India**, **Ukraine**, **Israel**, **Qatar**, **Russia**, **Guatemala**, and **US West Infrastructure**.

### 3. HuggingFace Zero-Shot Event Classification
- **Model:** `valhalla/distilbart-mnli-12-3`
- **Categories:** `Cyberattack`, `Armed Clash`, `Protest or Civil Unrest`, `Explosive Bombing Attack`, `Military Deployment`, `Diplomatic Tension`.
- **Inference Distribution (300 Articles):**
  - **Protest or Civil Unrest:** 145 articles
  - **Cyberattack:** 83 articles
  - **Armed Clash:** 41 articles
  - **Diplomatic Tension:** 21 articles
  - **Military Deployment:** 9 articles
  - **Explosive Bombing Attack:** 1 article

### 4. Explainable Heuristic Severity Scorer
- **Score Range:** `1.0` (Low) to `10.0` (Critical)
- **Weighted Rule Matrix:**
  - Fatality & Death Keywords (`killed`, `dead`, `fatalities`): **+3.0**
  - Casualty Count Extraction (`\b(\d+)\s+(killed|injured)\b`): **+2.5**
  - Kinetic Strike Weaponry (`airstrike`, `missile`, `bombing`, `nuclear`): **+2.5**
  - Cyber & Critical Infrastructure Breach (`cyberattack`, `ransomware`, `blackout`): **+1.5**
  - Escalation & State Conflict Indicators (`state of emergency`, `retaliation`, `full-scale`): **+1.5**
  - Civil Unrest / Clash (`protest`, `riot`, `clash`): **+1.0**

### 5. Geocoding & Spatial Threat Heatmap
- **Geocoding:** `geopy.geocoders.Nominatim` with offline fallback cache.
- **Visualization:** `folium.CircleMarker` with dynamic radius scaled by severity score and conditional color mapping (`red` for severity > 6, `orange` otherwise) plus thermal density HeatMap layers (`folium.plugins.HeatMap`).

### 6. Predictive Threat & Next Attack Location Engine
- **Spatio-Temporal Equation:**
  $$\text{Risk Score} = \min\left(45.0 \cdot \text{Velocity} + 35.0 \cdot \frac{\text{Avg Severity}}{10} + 20.0 \cdot \frac{\text{Peak Severity}}{10}, 98.5\right)$$
- **Output:** Forecasts predicted attack target zones, risk probability percentages (0-100%), predicted attack windows (*Next 12-48 Hours*, *Next 3-7 Days*), and primary escalation drivers.

---

## Directory Structure & File Map

```text
c:/Python/BSERC-project/
├── app/
│   └── main.py                        # Streamlit web application dashboard
├── config/
│   └── settings.yaml                  # Pipeline & model parameters
├── data/
│   ├── raw/
│   │   ├── conflict_articles.csv      # Ingested dataset (300 articles)
│   │   └── conflict_articles.json
│   └── outputs/
│       ├── ner_processed_articles.csv # Entity-enriched dataset
│       ├── severity_scored_articles.csv# Scored dataset with explainable rules
│       ├── event_classified_articles.csv# Zero-shot classified events
│       ├── geocoded_threat_events.csv # Spatial lat/lon event mapping
│       └── threat_heatmap.html        # Interactive Folium map
├── src/
│   ├── ingestion/
│   │   ├── gdelt_collector.py         # GDELT 2.0 API data fetcher
│   │   ├── news_collector.py          # RSS feed scraper
│   │   └── run_ingestion.py           # Ingestion orchestrator
│   ├── preprocessing/
│   │   └── text_cleaner.py            # Trafilatura / Newspaper3k clean text extractor
│   ├── nlp/
│   │   ├── ner_extractor.py           # spaCy NER entity extractor
│   │   ├── event_classifier.py        # HuggingFace zero-shot event classifier
│   │   ├── severity_scorer.py         # Explainable rule-based severity scorer
│   │   ├── predictive_threat_engine.py# Next attack location forecaster
│   │   ├── run_ner.py                 # NER runner
│   │   ├── run_severity_analysis.py   # Severity scoring runner
│   │   └── run_event_classification.py# Zero-shot classification runner
│   └── visualization/
│       ├── map_builder.py             # Geopy & Folium CircleMarker map builder
│       └── heatmap.py                 # Heatmap HTML exporter
├── requirements.txt                   # Dependency manifest
├── threat_map.html                    # Root interactive threat map
└── README.md                          # Getting started instructions
```

---

## Installation & Deployment Guide

```powershell
# 1. Virtual Environment Setup
python -m venv venv
.\venv\Scripts\activate

# 2. Install Dependencies
pip install -r requirements.txt
python -m spacy download en_core_web_sm

# 3. Execute Complete Data & NLP Pipeline
python -m src.ingestion.run_ingestion
python -m src.nlp.run_ner
python -m src.nlp.run_severity_analysis
python -m src.nlp.run_event_classification
python -m src.visualization.heatmap

# 4. Launch Interactive Web Dashboard
python -m streamlit run app/main.py
```
