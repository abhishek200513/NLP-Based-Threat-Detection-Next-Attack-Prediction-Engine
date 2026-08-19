# NLP-Based Threat Detection from News/Text

An end-to-end NLP pipeline that ingests open-source news/conflict reports (GDELT, ACLED, RSS/NewsAPI), extracts actors/locations using Named Entity Recognition (NER), classifies event types, calculates threat severity scores, and visualizes threats on an interactive map and Streamlit dashboard.

---

## Directory Structure

```text
c:/Python/BSERC-project/
├── app/                     # Streamlit interactive dashboard app
│   └── main.py              # Streamlit entry point
├── config/                  # Configuration files
│   └── settings.yaml        # Pipeline settings, thresholds & model configurations
├── data/                    # Data storage directory (git-ignored)
│   ├── raw/                 # Ingested raw datasets (GDELT, ACLED, RSS/NewsAPI)
│   ├── processed/           # Cleaned & preprocessed articles/reports
│   └── outputs/             # Extracted entities, classifications & severity scores
├── models/                  # Fine-tuned model checkpoints & vectors
├── notebooks/               # Jupyter notebooks for EDA and experimentations
├── src/                     # Main source code package
│   ├── ingestion/           # Data fetchers (GDELT, ACLED, News API/RSS)
│   ├── preprocessing/       # Text cleaning, normalization & sentence segmentation
│   ├── nlp/                 # NER (spaCy/HF), Event Classification (BERT/Zero-Shot) & Severity Scorer
│   ├── visualization/       # Interactive mapping (Folium/Plotly) & threat heatmap generation
│   └── utils/               # Helper utilities, logger & configuration loading
├── tests/                   # Unit & integration tests
├── .env.example             # Template for API keys and environment variables
├── .gitignore               # Ignored files (data, cache, virtual environments)
└── requirements.txt         # Required Python packages
```

---

## Getting Started

### 1. Requirements & Virtual Environment
```bash
python -m venv venv
# On Windows:
venv\Scripts\activate
# On Linux/macOS:
source venv/bin/activate

pip install -r requirements.txt
python -m spacy download en_core_web_sm
```

### 2. Running Streamlit Dashboard
```bash
streamlit run app/main.py
```
