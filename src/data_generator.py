"""
data_generator.py — Synthetic data factory for AI Shopping Impact Dashboard.

Generates three realistic datasets:
  1. country_metrics.csv  — per-country AI adoption & business KPIs
  2. yearly_growth.csv    — global AI usage trends 2018-2026
  3. global_data.csv      — long-form table merging country + year data
"""

import numpy as np
import pandas as pd
import os

SEED = 42
rng = np.random.default_rng(SEED)

# ──────────────────────────────────────────────────────────────────────────────
# COUNTRY MASTER LIST  (iso3, lat, lon, region, gdp tier, baseline adoption)
# ──────────────────────────────────────────────────────────────────────────────
COUNTRIES = [
    # North America
    {"country": "United States", "iso3": "USA", "lat": 37.09, "lon": -95.71,
     "region": "North America", "gdp_tier": "high", "base_adoption": 78},
    {"country": "Canada", "iso3": "CAN", "lat": 56.13, "lon": -106.35,
     "region": "North America", "gdp_tier": "high", "base_adoption": 71},
    {"country": "Mexico", "iso3": "MEX", "lat": 23.63, "lon": -102.55,
     "region": "North America", "gdp_tier": "mid", "base_adoption": 48},

    # Europe
    {"country": "United Kingdom", "iso3": "GBR", "lat": 55.38, "lon": -3.44,
     "region": "Europe", "gdp_tier": "high", "base_adoption": 75},
    {"country": "Germany", "iso3": "DEU", "lat": 51.17, "lon": 10.45,
     "region": "Europe", "gdp_tier": "high", "base_adoption": 72},
    {"country": "France", "iso3": "FRA", "lat": 46.23, "lon": 2.21,
     "region": "Europe", "gdp_tier": "high", "base_adoption": 69},
    {"country": "Sweden", "iso3": "SWE", "lat": 60.13, "lon": 18.64,
     "region": "Europe", "gdp_tier": "high", "base_adoption": 74},
    {"country": "Netherlands", "iso3": "NLD", "lat": 52.13, "lon": 5.29,
     "region": "Europe", "gdp_tier": "high", "base_adoption": 73},
    {"country": "Spain", "iso3": "ESP", "lat": 40.46, "lon": -3.75,
     "region": "Europe", "gdp_tier": "high", "base_adoption": 62},
    {"country": "Italy", "iso3": "ITA", "lat": 41.87, "lon": 12.57,
     "region": "Europe", "gdp_tier": "high", "base_adoption": 58},
    {"country": "Poland", "iso3": "POL", "lat": 51.92, "lon": 19.15,
     "region": "Europe", "gdp_tier": "mid", "base_adoption": 52},
    {"country": "Norway", "iso3": "NOR", "lat": 60.47, "lon": 8.47,
     "region": "Europe", "gdp_tier": "high", "base_adoption": 76},
    {"country": "Denmark", "iso3": "DNK", "lat": 56.26, "lon": 9.50,
     "region": "Europe", "gdp_tier": "high", "base_adoption": 75},

    # Asia-Pacific
    {"country": "China", "iso3": "CHN", "lat": 35.86, "lon": 104.20,
     "region": "Asia-Pacific", "gdp_tier": "high", "base_adoption": 82},
    {"country": "Japan", "iso3": "JPN", "lat": 36.20, "lon": 138.25,
     "region": "Asia-Pacific", "gdp_tier": "high", "base_adoption": 70},
    {"country": "South Korea", "iso3": "KOR", "lat": 35.91, "lon": 127.77,
     "region": "Asia-Pacific", "gdp_tier": "high", "base_adoption": 79},
    {"country": "India", "iso3": "IND", "lat": 20.59, "lon": 78.96,
     "region": "Asia-Pacific", "gdp_tier": "mid", "base_adoption": 61},
    {"country": "Australia", "iso3": "AUS", "lat": -25.27, "lon": 133.78,
     "region": "Asia-Pacific", "gdp_tier": "high", "base_adoption": 68},
    {"country": "Singapore", "iso3": "SGP", "lat": 1.35, "lon": 103.82,
     "region": "Asia-Pacific", "gdp_tier": "high", "base_adoption": 81},
    {"country": "Indonesia", "iso3": "IDN", "lat": -0.79, "lon": 113.92,
     "region": "Asia-Pacific", "gdp_tier": "mid", "base_adoption": 54},
    {"country": "Vietnam", "iso3": "VNM", "lat": 14.06, "lon": 108.28,
     "region": "Asia-Pacific", "gdp_tier": "low", "base_adoption": 46},
    {"country": "Thailand", "iso3": "THA", "lat": 15.87, "lon": 100.99,
     "region": "Asia-Pacific", "gdp_tier": "mid", "base_adoption": 50},
    {"country": "New Zealand", "iso3": "NZL", "lat": -40.90, "lon": 174.89,
     "region": "Asia-Pacific", "gdp_tier": "high", "base_adoption": 67},

    # Middle East & Africa
    {"country": "UAE", "iso3": "ARE", "lat": 23.42, "lon": 53.85,
     "region": "Middle East & Africa", "gdp_tier": "high", "base_adoption": 73},
    {"country": "Saudi Arabia", "iso3": "SAU", "lat": 23.89, "lon": 45.08,
     "region": "Middle East & Africa", "gdp_tier": "high", "base_adoption": 65},
    {"country": "South Africa", "iso3": "ZAF", "lat": -30.56, "lon": 22.94,
     "region": "Middle East & Africa", "gdp_tier": "mid", "base_adoption": 43},
    {"country": "Nigeria", "iso3": "NGA", "lat": 9.08, "lon": 8.68,
     "region": "Middle East & Africa", "gdp_tier": "low", "base_adoption": 30},
    {"country": "Egypt", "iso3": "EGY", "lat": 26.82, "lon": 30.80,
     "region": "Middle East & Africa", "gdp_tier": "low", "base_adoption": 37},
    {"country": "Kenya", "iso3": "KEN", "lat": -0.02, "lon": 37.91,
     "region": "Middle East & Africa", "gdp_tier": "low", "base_adoption": 28},

    # Latin America
    {"country": "Brazil", "iso3": "BRA", "lat": -14.24, "lon": -51.93,
     "region": "Latin America", "gdp_tier": "mid", "base_adoption": 55},
    {"country": "Argentina", "iso3": "ARG", "lat": -38.42, "lon": -63.62,
     "region": "Latin America", "gdp_tier": "mid", "base_adoption": 48},
    {"country": "Colombia", "iso3": "COL", "lat": 4.57, "lon": -74.30,
     "region": "Latin America", "gdp_tier": "mid", "base_adoption": 42},
    {"country": "Chile", "iso3": "CHL", "lat": -35.68, "lon": -71.54,
     "region": "Latin America", "gdp_tier": "mid", "base_adoption": 50},
]


def _noise(n: int, scale: float = 3.0) -> np.ndarray:
    return rng.normal(0, scale, n)


def generate_country_metrics() -> pd.DataFrame:
    """
    Per-country static snapshot (latest year = 2026).
    Strong positive correlation: adoption → revenue_growth → satisfaction.
    """
    records = []
    for c in COUNTRIES:
        adp = float(np.clip(c["base_adoption"] + _noise(1, 3.5), 20, 95))

        # Revenue growth scales with adoption (high adopters gain more)
        rev = float(np.clip(adp * 0.55 + _noise(1, 4.0) + 5, 8, 70))

        # Customer satisfaction 60–98 correlated to adoption
        sat = float(np.clip(55 + adp * 0.42 + _noise(1, 2.5), 58, 98))

        # Conversion rate improvement 10–65 %
        conv = float(np.clip(adp * 0.62 + _noise(1, 3.5) + 5, 10, 65))

        records.append({
            "country":                      c["country"],
            "iso3":                         c["iso3"],
            "lat":                          c["lat"],
            "lon":                          c["lon"],
            "region":                       c["region"],
            "gdp_tier":                     c["gdp_tier"],
            "ai_adoption_percent":          round(adp, 2),
            "revenue_growth_percent":       round(rev, 2),
            "customer_satisfaction":        round(sat, 2),
            "conversion_rate_improvement":  round(conv, 2),
        })
    return pd.DataFrame(records)


def generate_yearly_growth() -> pd.DataFrame:
    """
    Global aggregated trend from 2018 to 2026.
    Each metric compounds at a realistic growth rate with noise.
    """
    years = list(range(2018, 2027))
    # Base values for 2018
    ai_search   = 14.0   # % of e-commerce using AI search
    rev_growth  = 9.0    # % YoY global e-commerce revenue growth
    rec_usage   = 18.0   # % of purchases influenced by AI recs

    rows = []
    for yr in years:
        rows.append({
            "year":                 yr,
            "ai_search_usage":      round(float(np.clip(ai_search  + _noise(1, 1.2), 10, 98)), 2),
            "revenue_growth":       round(float(np.clip(rev_growth + _noise(1, 0.9),  6, 65)), 2),
            "recommendation_usage": round(float(np.clip(rec_usage  + _noise(1, 1.5), 14, 98)), 2),
        })
        # Compound growth — slightly faster adoption each year (S-curve)
        ai_search  = min(ai_search  * 1.28, 97)
        rev_growth = min(rev_growth * 1.18, 64)
        rec_usage  = min(rec_usage  * 1.26, 97)

    return pd.DataFrame(rows)


def generate_global_data(country_df: pd.DataFrame, yearly_df: pd.DataFrame) -> pd.DataFrame:
    """
    Long-form table: cross-product country × year.
    Simulates each country's progression — earlier years have lower adoption.
    """
    rows = []
    for _, c in country_df.iterrows():
        adp_2026 = c["ai_adoption_percent"]
        rev_2026 = c["revenue_growth_percent"]
        # walk backwards from 2026: adoption was lower in earlier years
        for _, y in yearly_df.iterrows():
            yr = y["year"]
            scale = y["ai_search_usage"] / yearly_df["ai_search_usage"].iloc[-1]
            adp = round(float(np.clip(adp_2026 * scale + _noise(1, 1.8), 5, 95)), 2)
            rev = round(float(np.clip(rev_2026 * scale + _noise(1, 1.5), 3, 70)), 2)
            rows.append({
                "year":                         yr,
                "country":                      c["country"],
                "region":                       c["region"],
                "ai_adoption_percent":          adp,
                "revenue_growth_percent":       rev,
                "customer_satisfaction":        round(float(c["customer_satisfaction"]) * scale * 0.92 + 5, 2),
                "conversion_rate_improvement":  round(float(c["conversion_rate_improvement"]) * scale, 2),
            })
    return pd.DataFrame(rows)


def save_all(out_dir: str = "data") -> None:
    os.makedirs(out_dir, exist_ok=True)

    cm = generate_country_metrics()
    yg = generate_yearly_growth()
    gd = generate_global_data(cm, yg)

    cm.to_csv(os.path.join(out_dir, "country_metrics.csv"), index=False)
    yg.to_csv(os.path.join(out_dir, "yearly_growth.csv"),   index=False)
    gd.to_csv(os.path.join(out_dir, "global_data.csv"),     index=False)

    print(f"[data_generator] Saved country_metrics ({len(cm)}), "
          f"yearly_growth ({len(yg)}), global_data ({len(gd)}) → {out_dir}/")


if __name__ == "__main__":
    save_all()
