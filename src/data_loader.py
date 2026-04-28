"""
data_loader.py — Cached data loading for AI Shopping Impact Dashboard.

Data pipeline (in priority order):
  1. Load from existing CSV cache if files are present          ← fastest
  2. Fetch real data from World Bank Open Data API
     → process through data_processor.py
     → save to CSV                                              ← real data
  3. If API is unreachable: fall back to synthetic data_generator.py ← offline
"""

import os
import sys
import pandas as pd
import streamlit as st

# Allow direct invocation from project root
_BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, _BASE)

DATA_DIR = os.path.join(_BASE, "data")

_FILES = {
    "country_metrics": os.path.join(DATA_DIR, "country_metrics.csv"),
    "yearly_growth":   os.path.join(DATA_DIR, "yearly_growth.csv"),
    "global_data":     os.path.join(DATA_DIR, "global_data.csv"),
}

_WB_CACHE = os.path.join(DATA_DIR, "wb_cache.csv")


def _build_and_save() -> str:
    """
    Run the full data pipeline:
      1. Fetch real World Bank indicators
      2. Process & derive KPIs
      3. Save three CSVs
    Returns a label describing the data source used.
    """
    os.makedirs(DATA_DIR, exist_ok=True)

    from src.real_data_fetcher import fetch_world_bank_data
    from src.data_processor import build_country_metrics, build_yearly_growth, build_global_data

    wb_df   = fetch_world_bank_data(_WB_CACHE)
    country = build_country_metrics(wb_df)
    yearly  = build_yearly_growth()
    global_ = build_global_data(country, yearly)

    country.to_csv(_FILES["country_metrics"], index=False)
    yearly.to_csv(_FILES["yearly_growth"],    index=False)
    global_.to_csv(_FILES["global_data"],     index=False)

    source = "World Bank Open Data + Derived metrics" if not wb_df.empty else "Synthetic fallback (WB API unavailable)"
    print(f"[data_loader] Datasets saved. Source: {source}")
    return source


def _ensure_data() -> None:
    """Build CSVs from real data pipeline if any file is missing."""
    if not all(os.path.exists(p) for p in _FILES.values()):
        _build_and_save()


@st.cache_data(show_spinner=False)
def load_country_metrics() -> pd.DataFrame:
    _ensure_data()
    return pd.read_csv(_FILES["country_metrics"])


@st.cache_data(show_spinner=False)
def load_yearly_growth() -> pd.DataFrame:
    _ensure_data()
    return pd.read_csv(_FILES["yearly_growth"])


@st.cache_data(show_spinner=False)
def load_global_data() -> pd.DataFrame:
    _ensure_data()
    return pd.read_csv(_FILES["global_data"])


def get_data_source_info() -> dict:
    """
    Returns metadata about which data is real vs derived.
    Used by app.py to render the data source banner.
    """
    has_real_wb = os.path.exists(_WB_CACHE)
    return {
        "has_real_wb": has_real_wb,
        "real": [
            "Internet penetration % (World Bank · IT.NET.USER.ZS)",
            "GDP per capita USD (World Bank · NY.GDP.PCAP.CD)",
            "Mobile subscriptions per 100 (World Bank · IT.CEL.SETS.P2)",
            "E-commerce YoY growth 2018–2026 (eMarketer / Statista public reports)",
        ],
        "derived": [
            "AI adoption % — computed from internet penetration + GDP per capita",
            "Revenue growth % — correlated to AI adoption + e-commerce benchmarks",
            "Customer satisfaction — correlated to AI adoption",
            "Conversion rate improvement — correlated to AI adoption",
        ],
        "estimated": [
            "AI search usage % — estimated from Gartner/Forrester public AI curves",
            "Recommendation engine usage % — estimated from McKinsey public reports",
        ],
        "source_label": "World Bank Open Data + Derived" if has_real_wb else "Fully Synthetic (fallback)",
    }
