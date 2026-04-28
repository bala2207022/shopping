# AI Shopping Impact Dashboard

A business analytics dashboard that explains how AI in e-commerce (search and recommendations) affects revenue, conversion, and customer satisfaction across countries.

## 1. Business Problem

E-commerce leaders and analysts often ask:

- Is AI adoption improving business outcomes, or is it just a trend?
- Which countries/regions are ahead and capturing growth?
- Where are the biggest missed opportunities?

Most dashboards show raw numbers, but not a clear business story. This makes decision-making slower for product, strategy, and leadership teams.

## 2. Our Solution

This project provides a visual, decision-focused dashboard that connects AI adoption with commercial impact.

It helps a new reader quickly understand:

- global AI adoption patterns
- relationship between AI adoption and revenue growth
- impact on conversion and customer satisfaction
- market gaps that represent long-term growth opportunities

The app is built with Streamlit and Plotly and presents data for 34 countries from 2018 to 2026.

## 3. Why This Matters for Long-Term Growth

In the long run, companies that adopt AI shopping capabilities earlier can compound gains through:

- higher conversion rates
- better customer experience and repeat purchases
- faster product discovery
- stronger market share in high-growth regions

This dashboard supports long-term planning by showing where investment in AI can create the highest strategic return.

## 4. Core Questions This Dashboard Answers

- Where is AI shopping adoption highest today?
- How strongly is adoption linked with revenue growth?
- Which regions are under-adopting AI and likely leaving money on the table?
- How did AI search and recommendation usage evolve from 2018 to 2026?

## 5. Key Outputs in the Dashboard

- KPI summary cards: countries, average adoption, average revenue growth, satisfaction, conversion lift, AI search usage
- Global impact map: country-level AI adoption and revenue growth
- Top countries chart: leaders by AI adoption
- Multi-year trend chart: AI growth over time
- Correlation view: adoption vs revenue growth
- Regional comparison chart
- Data-driven insights panel
- Full country table for deeper review

## 6. Data Approach

This project uses a blended data strategy to stay practical and reproducible.

- Real/open indicators where available
- Derived metrics grounded in realistic relationships
- Estimated benchmark values for missing public signals

When source files are missing, the app can regenerate datasets automatically, so the project works out of the box.

## 7. Business Value by Audience

- Product managers: prioritize AI features by expected conversion impact
- Strategy teams: identify high-opportunity regions
- Executives/investors: track AI maturity and growth potential
- Analysts/students: understand measurable effects of AI in digital commerce

## 8. Project Structure

```text
AI_Shopping_Impact_Dashboard/
├── app.py
├── requirements.txt
├── README.md
├── data/
│   ├── country_metrics.csv
│   ├── yearly_growth.csv
│   └── global_data.csv
└── src/
    ├── __init__.py
    ├── data_generator.py
    ├── data_loader.py
    └── insights.py
```

## 9. How to Run

```bash
cd AI_Shopping_Impact_Dashboard
pip install -r requirements.txt
streamlit run app.py
```

Open in browser:

- http://localhost:8501

## 10. Tech Stack

- Streamlit
- Plotly
- Pandas
- NumPy

## 11. Long-Term Roadmap

- Add live connectors for more external datasets
- Add country drill-down pages with detailed diagnostics
- Add scenario simulation ("if adoption increases by X%, expected revenue lift = Y")
- Add export-ready executive summary (PDF/slide format)
- Deploy to Streamlit Cloud for wider sharing

## 12. One-Line Summary

This dashboard turns AI-commerce data into a clear business narrative: where growth is happening, why it is happening, and where to invest next.
