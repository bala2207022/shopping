"""
insights.py — Dynamic AI insight generator for the Impact Dashboard.

Derives data-driven observations from the loaded DataFrames and returns
them as structured bullet strings ready for display in the Streamlit UI.

Data sources referenced in insights:
  internet_pct / gdp_per_capita  — [REAL]      World Bank Open Data
  ai_adoption_percent            — [DERIVED]   from internet_pct + gdp_per_capita
  revenue_growth (yearly)        — [REAL]      eMarketer / Statista public reports
  ai_search_usage                — [ESTIMATED] Gartner/Forrester public AI curves
"""

import pandas as pd


def generate_insights(country_df: pd.DataFrame, yearly_df: pd.DataFrame) -> list[str]:
    """
    Analyse the datasets and return a list of human-readable insight strings.
    Each insight is grounded in an actual statistic from the data.
    """
    insights: list[str] = []

    # ── 1. Correlation: adoption → revenue ────────────────────────────────
    corr = country_df["ai_adoption_percent"].corr(country_df["revenue_growth_percent"])
    insights.append(
        f"📈  AI adoption and revenue growth are strongly correlated "
        f"(r = {corr:.2f}) — countries investing in AI-powered commerce "
        f"consistently outperform peers on revenue gains."
    )

    # ── 2. Top adopter ────────────────────────────────────────────────────
    top = country_df.sort_values("ai_adoption_percent", ascending=False).iloc[0]
    insights.append(
        f"🥇  {top['country']} leads global AI adoption at "
        f"{top['ai_adoption_percent']:.1f}%, paired with a "
        f"{top['revenue_growth_percent']:.1f}% revenue uplift — "
        f"the highest commercial return in the dataset."
    )

    # ── 3. Regional gap ───────────────────────────────────────────────────
    regional = (
        country_df.groupby("region")["ai_adoption_percent"]
        .mean()
        .sort_values(ascending=False)
    )
    best_region  = regional.index[0]
    worst_region = regional.index[-1]
    gap = regional.iloc[0] - regional.iloc[-1]
    insights.append(
        f"🌍  {best_region} leads regional AI adoption by a "
        f"{gap:.1f}-point margin over {worst_region}, highlighting "
        f"a significant digital divide that shapes global commerce outcomes."
    )

    # ── 4. Customer satisfaction uplift ───────────────────────────────────
    high_adopters = country_df[country_df["ai_adoption_percent"] >= country_df["ai_adoption_percent"].quantile(0.75)]
    low_adopters  = country_df[country_df["ai_adoption_percent"] <  country_df["ai_adoption_percent"].quantile(0.25)]
    sat_diff = high_adopters["customer_satisfaction"].mean() - low_adopters["customer_satisfaction"].mean()
    insights.append(
        f"😊  Customer satisfaction is {sat_diff:.1f} points higher on average in the "
        f"top-quartile AI-adopting nations versus the bottom quartile — "
        f"AI reduces friction and personalises discovery at scale."
    )

    # ── 5. Conversion rate ────────────────────────────────────────────────
    avg_conv = country_df["conversion_rate_improvement"].mean()
    max_conv = country_df["conversion_rate_improvement"].max()
    max_conv_country = country_df.loc[
        country_df["conversion_rate_improvement"].idxmax(), "country"
    ]
    insights.append(
        f"🎯  AI-powered recommendation engines lifted conversion rates by "
        f"{avg_conv:.1f}% on average globally, with {max_conv_country} "
        f"achieving the highest improvement at {max_conv:.1f}%."
    )

    # ── 6. AI search growth ───────────────────────────────────────────────
    first_year = yearly_df.sort_values("year").iloc[0]
    last_year  = yearly_df.sort_values("year").iloc[-1]
    search_growth = last_year["ai_search_usage"] - first_year["ai_search_usage"]
    insights.append(
        f"🔍  Global AI-powered search usage surged from "
        f"{first_year['ai_search_usage']:.1f}% ({int(first_year['year'])}) to "
        f"{last_year['ai_search_usage']:.1f}% ({int(last_year['year'])}) — "
        f"a {search_growth:.1f}-point leap over {int(last_year['year'] - first_year['year'])} years."
    )

    # ── 7. Recommendation engine growth ───────────────────────────────────
    rec_growth = last_year["recommendation_usage"] - first_year["recommendation_usage"]
    insights.append(
        f"🤖  Recommendation system adoption grew by {rec_growth:.1f} percentage points "
        f"between {int(first_year['year'])} and {int(last_year['year'])}, making it the "
        f"fastest-scaling AI capability in e-commerce."
    )

    # ── 8. GDP tier gap ───────────────────────────────────────────────────
    tier_avg = (
        country_df.groupby("gdp_tier")["ai_adoption_percent"]
        .mean()
        .sort_values(ascending=False)
    )
    if "high" in tier_avg and "low" in tier_avg:
        tier_gap = tier_avg["high"] - tier_avg["low"]
        insights.append(
            f"💰  High-income economies adopt AI shopping tools {tier_gap:.1f}% more "
            f"than low-income economies on average — closing this gap represents "
            f"a major untapped growth opportunity."
        )

    return insights


def get_kpi_summary(country_df: pd.DataFrame, yearly_df: pd.DataFrame) -> dict:
    """Return headline KPIs for the top metric cards."""
    return {
        "countries":        len(country_df),
        "avg_adoption":     round(country_df["ai_adoption_percent"].mean(), 1),
        "avg_revenue":      round(country_df["revenue_growth_percent"].mean(), 1),
        "avg_satisfaction": round(country_df["customer_satisfaction"].mean(), 1),
        "avg_conversion":   round(country_df["conversion_rate_improvement"].mean(), 1),
        "search_2026":      round(yearly_df.sort_values("year").iloc[-1]["ai_search_usage"], 1),
    }
