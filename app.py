"""
app.py — AI Shopping Impact Dashboard: Global 3D Analytics
Streamlit premium data storytelling dashboard.
"""

import os
import sys

# ── Path setup ────────────────────────────────────────────────────────────────
_ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _ROOT)

import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

from src.data_loader import load_country_metrics, load_yearly_growth, load_global_data, get_data_source_info
from src.insights import generate_insights, get_kpi_summary


_REGION_COMPANY_HINTS = {
    "North America": ["Amazon", "Walmart", "Target", "Best Buy"],
    "Europe": ["Zalando", "Carrefour", "Otto", "Tesco"],
    "Asia-Pacific": ["Alibaba", "JD.com", "Rakuten", "Flipkart"],
    "Middle East & Africa": ["Noon", "Jumia", "Takealot", "Carrefour MENA"],
    "Latin America": ["Mercado Libre", "Magazine Luiza", "Falabella", "Americanas"],
}

_COUNTRY_COMPANY_HINTS = {
    "United States": ["Amazon", "Walmart", "Target"],
    "China": ["Alibaba", "JD.com", "Pinduoduo"],
    "India": ["Flipkart", "Amazon India", "Reliance Retail"],
    "United Kingdom": ["Tesco", "ASOS", "Ocado"],
    "Germany": ["Otto", "Zalando", "MediaMarkt"],
    "South Korea": ["Coupang", "SSG", "11st"],
    "Singapore": ["Lazada", "Shopee", "Qoo10"],
}

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="AI Shopping Impact Dashboard",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ── Global CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
/* ── Base ── */
html, body, [data-testid="stAppViewContainer"] {
    background-color: #0a0e1a;
    color: #e2e8f0;
    font-family: 'Inter', 'Segoe UI', sans-serif;
}
[data-testid="stHeader"] { background: transparent; }
[data-testid="stSidebar"] { background-color: #0d1220; }

/* ── Section headings ── */
.section-title {
    font-size: 1.6rem;
    font-weight: 700;
    color: #7dd3fc;
    letter-spacing: 0.04em;
    margin-bottom: 0.25rem;
}
.section-sub {
    font-size: 0.92rem;
    color: #94a3b8;
    margin-bottom: 1.4rem;
}
.divider {
    border: none;
    border-top: 1px solid #1e2d45;
    margin: 2.5rem 0 2rem 0;
}

/* ── KPI cards ── */
.kpi-card {
    background: linear-gradient(135deg, #0f1e35 0%, #162040 100%);
    border: 1px solid #1e3a5f;
    border-radius: 14px;
    padding: 1.2rem 1.4rem;
    text-align: center;
    box-shadow: 0 0 18px rgba(56, 189, 248, 0.08);
    transition: box-shadow 0.3s;
}
.kpi-card:hover { box-shadow: 0 0 28px rgba(56, 189, 248, 0.22); }
.kpi-value {
    font-size: 2.1rem;
    font-weight: 800;
    background: linear-gradient(90deg, #38bdf8, #818cf8);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    line-height: 1.1;
}
.kpi-label {
    font-size: 0.78rem;
    color: #64748b;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    margin-top: 0.35rem;
}

/* ── Insight pills ── */
.insight-card {
    background: linear-gradient(135deg, #0f1e35 0%, #13213d 100%);
    border-left: 3px solid #38bdf8;
    border-radius: 10px;
    padding: 1rem 1.2rem;
    margin-bottom: 0.85rem;
    font-size: 0.92rem;
    color: #cbd5e1;
    line-height: 1.6;
    box-shadow: 0 2px 12px rgba(56, 189, 248, 0.06);
}

/* ── Hero banner ── */
.hero-banner {
    background: linear-gradient(135deg, #06101e 0%, #0d1f3c 50%, #0a0e1a 100%);
    border: 1px solid #1e3a5f;
    border-radius: 18px;
    padding: 3rem 2.5rem 2.5rem 2.5rem;
    text-align: center;
    margin-bottom: 2rem;
    position: relative;
    overflow: hidden;
}
.hero-title {
    font-size: 2.8rem;
    font-weight: 900;
    background: linear-gradient(90deg, #38bdf8 0%, #818cf8 50%, #c084fc 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    line-height: 1.2;
    margin-bottom: 0.6rem;
}
.hero-sub {
    font-size: 1.1rem;
    color: #94a3b8;
    max-width: 700px;
    margin: 0 auto;
}
.hero-badge {
    display: inline-block;
    background: rgba(56,189,248,0.1);
    border: 1px solid rgba(56,189,248,0.3);
    border-radius: 999px;
    padding: 0.2rem 0.85rem;
    font-size: 0.76rem;
    color: #38bdf8;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    margin-bottom: 1.2rem;
}
</style>
""", unsafe_allow_html=True)


# ── Plotly dark theme defaults ─────────────────────────────────────────────────
_DARK_LAYOUT = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(color="#e2e8f0", family="Inter, Segoe UI, sans-serif"),
)
_GRID_STYLE = dict(
    gridcolor="#1e2d45",
    zerolinecolor="#1e2d45",
    linecolor="#1e2d45",
)


# ═══════════════════════════════════════════════════════════════════════════════
# DATA LOAD
# ═══════════════════════════════════════════════════════════════════════════════
with st.spinner("Loading global AI commerce data…"):
    country_df = load_country_metrics()
    yearly_df  = load_yearly_growth()
    global_df  = load_global_data()

insights    = generate_insights(country_df, yearly_df)
kpis        = get_kpi_summary(country_df, yearly_df)
data_source = get_data_source_info()


# ═══════════════════════════════════════════════════════════════════════════════
# SECTION 1 — HERO BANNER
# ═══════════════════════════════════════════════════════════════════════════════
st.markdown("""
<div class="hero-banner">
  <div class="hero-badge">Global Analytics Report · 2018 – 2026</div>
  <div class="hero-title">🌍 AI Shopping Impact Dashboard</div>
  <p class="hero-sub">
    How artificial intelligence transformed global e-commerce —
    adoption rates, revenue uplifts, and customer satisfaction across
    <strong style="color:#7dd3fc">34 countries</strong> and <strong style="color:#c084fc">9 years</strong> of data.
  </p>
</div>
""", unsafe_allow_html=True)


# ── KPI cards ─────────────────────────────────────────────────────────────────
c1, c2, c3, c4, c5, c6 = st.columns(6)
kpi_rows = [
    (c1, f"{kpis['countries']}",          "Countries Analysed"),
    (c2, f"{kpis['avg_adoption']}%",      "Avg AI Adoption"),
    (c3, f"{kpis['avg_revenue']}%",       "Avg Revenue Growth"),
    (c4, f"{kpis['avg_satisfaction']}",   "Avg Satisfaction Score"),
    (c5, f"{kpis['avg_conversion']}%",    "Avg Conversion Lift"),
    (c6, f"{kpis['search_2026']}%",       "AI Search Usage 2026"),
]
for col, val, label in kpi_rows:
    col.markdown(
        f'<div class="kpi-card"><div class="kpi-value">{val}</div>'
        f'<div class="kpi-label">{label}</div></div>',
        unsafe_allow_html=True,
    )

# ── Data source badge ─────────────────────────────────────────────────────────
st.markdown("<br>", unsafe_allow_html=True)
_wb_icon = "🟢" if data_source["has_real_wb"] else "🟡"
_wb_label = "World Bank Open Data (live)" if data_source["has_real_wb"] else "Synthetic fallback (WB API unavailable)"

with st.expander(f"{_wb_icon} Data Sources — {data_source['source_label']}", expanded=False):
    col_r, col_d, col_e = st.columns(3)
    col_r.markdown("**🟢 Real Data**")
    for item in data_source["real"]:
        col_r.markdown(f"- {item}")
    col_d.markdown("**🔵 Derived from Real Data**")
    for item in data_source["derived"]:
        col_d.markdown(f"- {item}")
    col_e.markdown("**🟡 Estimated (public benchmarks)**")
    for item in data_source["estimated"]:
        col_e.markdown(f"- {item}")

st.markdown('<hr class="divider">', unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════════════════════
# SECTION 2 — 🌍 GLOBAL MAP (HERO VISUAL)
# ═══════════════════════════════════════════════════════════════════════════════
st.markdown('<div class="section-title">🌍 Global AI Shopping Impact</div>', unsafe_allow_html=True)
st.markdown('<div class="section-sub">Marker size = AI adoption · Colour = revenue growth · Click any country bubble to open business details below</div>', unsafe_allow_html=True)

fig_map = go.Figure()

fig_map.add_trace(go.Scattergeo(
    lat=country_df["lat"] + 0.45,
    lon=country_df["lon"] + 0.6,
    mode="markers",
    marker=dict(
        size=country_df["ai_adoption_percent"] / 4.1,
        color="rgba(3, 8, 18, 0.65)",
        line=dict(width=0),
    ),
    hoverinfo="skip",
    showlegend=False,
))

fig_map.add_trace(go.Scattergeo(
    lat=country_df["lat"],
    lon=country_df["lon"],
    mode="markers",
    marker=dict(
        size=country_df["ai_adoption_percent"] / 4.5,
        color=country_df["revenue_growth_percent"],
        colorscale=[
            [0.0,  "#0d1f3c"],
            [0.2,  "#1e40af"],
            [0.45, "#2563eb"],
            [0.65, "#7c3aed"],
            [0.85, "#a855f7"],
            [1.0,  "#f472b6"],
        ],
        colorbar=dict(
            title=dict(text="Revenue Growth %", font=dict(color="#94a3b8", size=11)),
            tickfont=dict(color="#94a3b8", size=10),
            bgcolor="rgba(0,0,0,0)",
            bordercolor="#1e3a5f",
            thickness=12,
        ),
        sizemode="diameter",
        opacity=0.94,
        line=dict(width=1, color="rgba(255,255,255,0.28)"),
    ),
    customdata=country_df[["country", "ai_adoption_percent",
                            "revenue_growth_percent", "customer_satisfaction",
                            "conversion_rate_improvement", "region"]].values,
    hovertemplate=(
        "<b>%{customdata[0]}</b><br>"
        "Region: %{customdata[5]}<br>"
        "AI Adoption: <b>%{customdata[1]:.1f}%</b><br>"
        "Revenue Growth: <b>%{customdata[2]:.1f}%</b><br>"
        "Customer Satisfaction: <b>%{customdata[3]:.1f}</b><br>"
        "Conversion Lift: <b>%{customdata[4]:.1f}%</b>"
        "<extra></extra>"
    ),
    name="",
))

fig_map.update_layout(
    **_DARK_LAYOUT,
    height=520,
    clickmode="event+select",
    geo=dict(
        bgcolor="rgba(0,0,0,0)",
        showframe=False,
        showcoastlines=True,
        coastlinecolor="#2f4e77",
        coastlinewidth=0.7,
        showland=True,
        landcolor="#11203a",
        showocean=True,
        oceancolor="#081528",
        showcountries=True,
        countrycolor="#2f4e77",
        showlakes=False,
        projection_type="orthographic",
        projection_rotation=dict(lon=15, lat=15),
    ),
    margin=dict(l=0, r=0, t=10, b=0),
)

map_event = st.plotly_chart(
    fig_map,
    use_container_width=True,
    key="global_world_map",
    on_select="rerun",
)

selected_country = None
if map_event and map_event.get("selection") and map_event["selection"].get("points"):
    selected_point = map_event["selection"]["points"][0]
    point_custom = selected_point.get("customdata")
    if isinstance(point_custom, list) and point_custom:
        selected_country = point_custom[0]

if selected_country:
    row = country_df[country_df["country"] == selected_country].iloc[0]
    companies = _COUNTRY_COMPANY_HINTS.get(selected_country, _REGION_COMPANY_HINTS.get(row["region"], ["Leading local retailers"]))

    rev_growth = float(row["revenue_growth_percent"])
    adoption = float(row["ai_adoption_percent"])
    conv_lift = float(row["conversion_rate_improvement"])
    sat = float(row["customer_satisfaction"])

    growth_3y = ((1 + rev_growth / 100) ** 3 - 1) * 100
    growth_5y = ((1 + rev_growth / 100) ** 5 - 1) * 100

    st.markdown('<div class="section-title">📌 Selected Country Business View</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-sub">Country details from your click: adoption level, expected compounding growth, and relevant e-commerce players</div>', unsafe_allow_html=True)

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Country", selected_country)
    k2.metric("AI Adoption", f"{adoption:.1f}%")
    k3.metric("Revenue Growth", f"{rev_growth:.1f}%")
    k4.metric("Conversion Lift", f"{conv_lift:.1f}%")

    left, right = st.columns([1.3, 1])
    with left:
        st.markdown("**Top E-commerce Companies (reference list)**")
        for c in companies:
            st.markdown(f"- {c}")
    with right:
        st.markdown("**Growth After AI Adoption**")
        st.markdown(f"- 3-year compounded growth: **{growth_3y:.1f}%**")
        st.markdown(f"- 5-year compounded growth: **{growth_5y:.1f}%**")
        st.markdown(f"- Customer satisfaction score: **{sat:.1f} / 100**")
        st.caption("Projection assumes current annual growth rate remains stable.")

st.markdown('<hr class="divider">', unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════════════════════
# SECTION 3 — COUNTRY COMPARISON (BAR CHART)
# ═══════════════════════════════════════════════════════════════════════════════
st.markdown('<div class="section-title">🏆 Top Countries Using AI in Shopping</div>', unsafe_allow_html=True)
st.markdown('<div class="section-sub">Ranked by AI adoption percentage · labels shown on bars for quick reading</div>', unsafe_allow_html=True)

top10 = country_df.sort_values("ai_adoption_percent", ascending=False).head(10)

fig_bar = go.Figure()
fig_bar.add_trace(go.Bar(
    x=top10["country"],
    y=top10["ai_adoption_percent"],
    marker=dict(
        color=top10["ai_adoption_percent"],
        colorscale=[
            [0,   "#1e40af"],
            [0.5, "#7c3aed"],
            [1,   "#c084fc"],
        ],
        line=dict(width=0),
    ),
    text=top10["ai_adoption_percent"].apply(lambda v: f"{v:.1f}%"),
    textposition="outside",
    textfont=dict(color="#94a3b8", size=11),
    customdata=top10[["revenue_growth_percent", "customer_satisfaction", "region"]].values,
    hovertemplate=(
        "<b>%{x}</b><br>"
        "AI Adoption: <b>%{y:.1f}%</b><br>"
        "Revenue Growth: <b>%{customdata[0]:.1f}%</b><br>"
        "Customer Satisfaction: <b>%{customdata[1]:.1f}</b><br>"
        "Region: %{customdata[2]}"
        "<extra></extra>"
    ),
))
fig_bar.update_layout(
    **_DARK_LAYOUT,
    margin=dict(l=20, r=20, t=50, b=20),
    height=400,
    xaxis=dict(title="Country", **_GRID_STYLE, tickfont=dict(color="#94a3b8", size=11)),
    yaxis=dict(title="AI Adoption (%)", **_GRID_STYLE, tickfont=dict(color="#94a3b8")),
    showlegend=False,
)
st.plotly_chart(fig_bar, use_container_width=True)
st.markdown('<hr class="divider">', unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════════════════════
# SECTION 4 — GROWTH TRENDS (LINE CHART)
# ═══════════════════════════════════════════════════════════════════════════════
st.markdown('<div class="section-title">📈 Growth of AI in E-Commerce (2018–2026)</div>', unsafe_allow_html=True)
st.markdown('<div class="section-sub">Labeled trend lines for AI search usage, recommendation usage, and revenue growth</div>', unsafe_allow_html=True)

fig_line = go.Figure()

_LINE_SERIES = [
    ("ai_search_usage",      "AI Search Usage (%)",          "#38bdf8", "solid"),
    ("revenue_growth",       "Revenue Growth (%)",           "#a78bfa", "dot"),
    ("recommendation_usage", "Recommendation Engine (%)",    "#f472b6", "dashdot"),
]

for col, label, color, dash in _LINE_SERIES:
    fig_line.add_trace(go.Scatter(
        x=yearly_df["year"],
        y=yearly_df[col],
        mode="lines+markers",
        name=label,
        line=dict(color=color, width=2.5, dash=dash, shape="spline", smoothing=1.2),
        marker=dict(size=6, color=color, line=dict(width=1.5, color="#0a0e1a")),
        hovertemplate=f"<b>{label}</b><br>Year: %{{x}}<br>Value: %{{y:.1f}}%<extra></extra>",
    ))

last_point = yearly_df.sort_values("year").iloc[-1]
for col, label, color, _ in _LINE_SERIES:
    fig_line.add_annotation(
        x=last_point["year"],
        y=last_point[col],
        text=f"{label}: {last_point[col]:.1f}%",
        showarrow=False,
        xshift=12,
        font=dict(size=10, color=color),
        align="left",
        bgcolor="rgba(10,14,26,0.6)",
    )

fig_line.update_layout(
    **_DARK_LAYOUT,
    margin=dict(l=20, r=20, t=50, b=20),
    height=420,
    legend=dict(
        orientation="h",
        yanchor="bottom", y=1.02,
        xanchor="left",   x=0,
        font=dict(color="#94a3b8", size=11),
        bgcolor="rgba(0,0,0,0)",
    ),
    xaxis=dict(
        title="Year",
        tickmode="array",
        tickvals=yearly_df["year"].tolist(),
        **_GRID_STYLE,
        tickfont=dict(color="#94a3b8"),
    ),
    yaxis=dict(title="Percentage (%)", **_GRID_STYLE, tickfont=dict(color="#94a3b8")),
)
st.plotly_chart(fig_line, use_container_width=True)
st.markdown('<hr class="divider">', unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════════════════════
# SECTION 5 — RELATIONSHIP ANALYSIS (SCATTER)
# ═══════════════════════════════════════════════════════════════════════════════
st.markdown('<div class="section-title">🔵 AI Adoption vs Revenue Growth</div>', unsafe_allow_html=True)
st.markdown('<div class="section-sub">Each point = one country · colour by region · bubble size = customer satisfaction</div>', unsafe_allow_html=True)

_REGION_COLORS = {
    "North America":       "#38bdf8",
    "Europe":              "#818cf8",
    "Asia-Pacific":        "#f472b6",
    "Middle East & Africa":"#fb923c",
    "Latin America":       "#34d399",
}

fig_scatter = go.Figure()

for region, grp in country_df.groupby("region"):
    color = _REGION_COLORS.get(region, "#94a3b8")
    fig_scatter.add_trace(go.Scatter(
        x=grp["ai_adoption_percent"],
        y=grp["revenue_growth_percent"],
        mode="markers",
        name=region,
        marker=dict(
            size=grp["customer_satisfaction"] / 8,
            color=color,
            opacity=0.82,
            line=dict(width=1, color="rgba(255,255,255,0.15)"),
        ),
        customdata=grp[["country", "customer_satisfaction", "conversion_rate_improvement"]].values,
        hovertemplate=(
            "<b>%{customdata[0]}</b><br>"
            "AI Adoption: <b>%{x:.1f}%</b><br>"
            "Revenue Growth: <b>%{y:.1f}%</b><br>"
            "Satisfaction: <b>%{customdata[1]:.1f}</b><br>"
            "Conversion Lift: <b>%{customdata[2]:.1f}%</b>"
            "<extra></extra>"
        ),
    ))

# Trendline (OLS)
x_vals = country_df["ai_adoption_percent"].sort_values()
slope = country_df["revenue_growth_percent"].corr(country_df["ai_adoption_percent"])
mean_x = country_df["ai_adoption_percent"].mean()
mean_y = country_df["revenue_growth_percent"].mean()
std_x  = country_df["ai_adoption_percent"].std()
std_y  = country_df["revenue_growth_percent"].std()
corr_r = country_df["ai_adoption_percent"].corr(country_df["revenue_growth_percent"])
trend_slope = corr_r * std_y / std_x
trend_y = mean_y + trend_slope * (x_vals - mean_x)

fig_scatter.add_trace(go.Scatter(
    x=x_vals,
    y=trend_y,
    mode="lines",
    name="Trend",
    line=dict(color="rgba(255,255,255,0.2)", width=1.5, dash="dot"),
    hoverinfo="skip",
))

fig_scatter.update_layout(
    **_DARK_LAYOUT,
    margin=dict(l=20, r=20, t=50, b=20),
    height=440,
    legend=dict(
        font=dict(color="#94a3b8", size=11),
        bgcolor="rgba(0,0,0,0)",
        bordercolor="#1e3a5f",
        borderwidth=1,
    ),
    xaxis=dict(title="AI Adoption (%)", **_GRID_STYLE, tickfont=dict(color="#94a3b8")),
    yaxis=dict(title="Revenue Growth (%)", **_GRID_STYLE, tickfont=dict(color="#94a3b8")),
)
st.plotly_chart(fig_scatter, use_container_width=True)
st.markdown('<hr class="divider">', unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════════════════════
# SECTION 5b — REGIONAL BREAKDOWN (GROUPED BAR)
# ═══════════════════════════════════════════════════════════════════════════════
st.markdown('<div class="section-title">🌐 Regional AI Performance Breakdown</div>', unsafe_allow_html=True)
st.markdown('<div class="section-sub">Average KPIs per world region — adoption, revenue, and satisfaction side-by-side</div>', unsafe_allow_html=True)

regional_avg = (
    country_df.groupby("region")[
        ["ai_adoption_percent", "revenue_growth_percent", "customer_satisfaction"]
    ]
    .mean()
    .reset_index()
    .sort_values("ai_adoption_percent", ascending=False)
)

fig_region = go.Figure()
_KPI_COLS = [
    ("ai_adoption_percent",    "AI Adoption (%)",      "#38bdf8"),
    ("revenue_growth_percent", "Revenue Growth (%)",   "#a78bfa"),
    ("customer_satisfaction",  "Customer Satisfaction","#f472b6"),
]
for col, label, color in _KPI_COLS:
    fig_region.add_trace(go.Bar(
        x=regional_avg["region"],
        y=regional_avg[col],
        name=label,
        marker_color=color,
        opacity=0.85,
    ))
fig_region.update_layout(
    **_DARK_LAYOUT,
    margin=dict(l=20, r=20, t=50, b=20),
    barmode="group",
    height=380,
    legend=dict(font=dict(color="#94a3b8", size=11), bgcolor="rgba(0,0,0,0)"),
    xaxis=dict(**_GRID_STYLE, tickfont=dict(color="#94a3b8", size=11)),
    yaxis=dict(title="Score / %", **_GRID_STYLE, tickfont=dict(color="#94a3b8")),
)
st.plotly_chart(fig_region, use_container_width=True)
st.markdown('<hr class="divider">', unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════════════════════
# SECTION 6 — AI INSIGHTS
# ═══════════════════════════════════════════════════════════════════════════════
st.markdown('<div class="section-title">🧠 AI-Generated Insights</div>', unsafe_allow_html=True)
st.markdown('<div class="section-sub">Data-driven observations automatically derived from the global dataset</div>', unsafe_allow_html=True)

col_a, col_b = st.columns(2)
for i, insight in enumerate(insights):
    target = col_a if i % 2 == 0 else col_b
    target.markdown(f'<div class="insight-card">{insight}</div>', unsafe_allow_html=True)

st.markdown('<hr class="divider">', unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════════════════════
# SECTION 7 — FULL DATA TABLE (COLLAPSED)
# ═══════════════════════════════════════════════════════════════════════════════
with st.expander("📋  View Full Country Data Table", expanded=False):
    display_df = (
        country_df[[
            "country", "region", "ai_adoption_percent",
            "revenue_growth_percent", "customer_satisfaction",
            "conversion_rate_improvement"
        ]]
        .sort_values("ai_adoption_percent", ascending=False)
        .reset_index(drop=True)
        .rename(columns={
            "country":                     "Country",
            "region":                      "Region",
            "ai_adoption_percent":         "AI Adoption (%)",
            "revenue_growth_percent":      "Revenue Growth (%)",
            "customer_satisfaction":       "Customer Satisfaction",
            "conversion_rate_improvement": "Conversion Lift (%)",
        })
    )
    st.dataframe(
        display_df,
        use_container_width=True,
        hide_index=True,
    )


# ── Footer ────────────────────────────────────────────────────────────────────
st.markdown("""
<div style="text-align:center; color:#334155; font-size:0.78rem; padding:2rem 0 0.5rem 0;">
    AI Shopping Impact Dashboard · Global 3D Analytics ·
    Real data: <strong>World Bank Open Data</strong> (IT.NET.USER.ZS, NY.GDP.PCAP.CD, IT.CEL.SETS.P2) ·
    E-commerce growth: <strong>eMarketer / Statista public reports</strong> ·
    AI adoption: <strong>Derived from real indicators</strong> · Built with Streamlit &amp; Plotly
</div>
""", unsafe_allow_html=True)
