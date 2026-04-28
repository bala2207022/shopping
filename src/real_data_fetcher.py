"""
real_data_fetcher.py — Fetches real macroeconomic data from the World Bank Open Data API.

No API key required. Free and public.
Docs: https://datahelpdesk.worldbank.org/knowledgebase/articles/889392

DATA FETCHED (all columns marked [REAL]):
  IT.NET.USER.ZS  — Internet users (% of population)        [REAL]
  NY.GDP.PCAP.CD  — GDP per capita (current USD)            [REAL]
  IT.CEL.SETS.P2  — Mobile cellular subscriptions per 100   [REAL]

Caches results to data/wb_cache.csv for 30 days to avoid repeated API calls.
Falls back to empty DataFrame if the API is unreachable.
"""

import os
import datetime

import requests
import pandas as pd

# ── Config ────────────────────────────────────────────────────────────────────
WB_BASE    = "https://api.worldbank.org/v2"
CACHE_DAYS = 30
TIMEOUT    = 20  # seconds per API call

# ── World Bank indicator codes ─────────────────────────────────────────────────
# All three are REAL data from World Bank Open Data
INDICATORS = {
    "internet_pct":   "IT.NET.USER.ZS",  # [REAL] Internet users % of population
    "gdp_per_capita": "NY.GDP.PCAP.CD",  # [REAL] GDP per capita, current USD
    "mobile_per_100": "IT.CEL.SETS.P2",  # [REAL] Mobile cellular subscriptions per 100
}

# ── 33 countries we track (ISO3) ───────────────────────────────────────────────
ISO3_LIST = [
    "USA", "CAN", "MEX",                              # North America
    "GBR", "DEU", "FRA", "SWE", "NLD",
    "ESP", "ITA", "POL", "NOR", "DNK",               # Europe
    "CHN", "JPN", "KOR", "IND", "AUS",
    "SGP", "IDN", "VNM", "THA", "NZL",               # Asia-Pacific
    "ARE", "SAU", "ZAF", "NGA", "EGY", "KEN",        # Middle East & Africa
    "BRA", "ARG", "COL", "CHL",                       # Latin America
]


def _fetch_one(code: str) -> "pd.Series":
    """
    Fetch the most recent available value of one World Bank indicator
    for all 33 countries.  Returns a Series indexed by ISO3.
    """
    url = f"{WB_BASE}/country/{';'.join(ISO3_LIST)}/indicator/{code}"
    params = {
        "format":   "json",
        "per_page": 500,
        "mrv":      5,        # return up to 5 most-recent years per country
    }

    try:
        resp = requests.get(url, params=params, timeout=TIMEOUT)
        resp.raise_for_status()
        payload = resp.json()

        if len(payload) < 2 or not payload[1]:
            return pd.Series(dtype=float)

        rows = [
            {
                "iso3":  item.get("countryiso3code", ""),
                "year":  int(item["date"]),
                "value": float(item["value"]),
            }
            for item in payload[1]
            if item.get("value") is not None
        ]
        if not rows:
            return pd.Series(dtype=float)

        df = pd.DataFrame(rows)
        df = df[df["iso3"].isin(ISO3_LIST)]

        # Keep only the most recent available year per country
        latest = (
            df.sort_values("year", ascending=False)
            .groupby("iso3")
            .first()["value"]
        )
        return latest

    except Exception as exc:
        print(f"[WB API] Failed to fetch {code}: {exc}")
        return pd.Series(dtype=float)


def fetch_world_bank_data(cache_path: str = "data/wb_cache.csv") -> pd.DataFrame:
    """
    Fetch all three World Bank indicators for 33 countries.

    Returns a DataFrame with columns:
        iso3 | internet_pct | gdp_per_capita | mobile_per_100

    Caches to `cache_path` for CACHE_DAYS days.
    Returns empty DataFrame if network is unavailable.
    """
    os.makedirs(os.path.dirname(cache_path) or ".", exist_ok=True)

    # ── Return from cache if still fresh ──────────────────────────────────────
    if os.path.exists(cache_path):
        age_days = (
            datetime.datetime.now().timestamp() - os.path.getmtime(cache_path)
        ) / 86400
        if age_days < CACHE_DAYS:
            print(f"[WB API] Using cached data ({cache_path}, {age_days:.1f}d old)")
            return pd.read_csv(cache_path)

    # ── Fetch live from World Bank API ────────────────────────────────────────
    print("[WB API] Fetching live data from World Bank Open Data…")
    series = {}
    for name, code in INDICATORS.items():
        s = _fetch_one(code)
        if not s.empty:
            s.name = name
            series[name] = s

    if not series:
        print("[WB API] All fetches failed — will fall back to synthetic data.")
        return pd.DataFrame()

    result = (
        pd.concat(series.values(), axis=1)
        .reset_index()
        .rename(columns={"iso3": "iso3"})
    )

    result.to_csv(cache_path, index=False)
    print(f"[WB API] Saved {len(result)} countries → {cache_path}")
    return result
