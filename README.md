# E-Commerce Clickstream Analytics & Funnel Tracker

An end-to-end data analytics and experimentation project that tracks user behavior across an e-commerce conversion funnel (`page_view` → `product_view` → `add_to_cart` → `begin_checkout` → `purchase`), identifies drop-off bottlenecks by device and traffic source, quantifies cart abandonment revenue loss, and evaluates a checkout A/B test using a two-proportion Z-test.

## Architecture
`Synthetic Event Generator (Python)` → `DuckDB Warehouse` → `SQL Funnel Queries & SciPy Z-Test` → `Interactive Streamlit + Plotly Dashboard`

## Tech Stack
* **Data & Analytics:** Python, Pandas, NumPy, DuckDB, SQL
* **Experimentation & Stats:** SciPy (`scipy.stats.norm` two-proportion Z-test)
* **Visualization & App:** Streamlit, Plotly

## Key Findings
* **Overall Conversion:** `8.06%` of sessions completed a purchase across 25,000 simulated sessions.
* **Cart Abandonment:** `64.72%` abandonment rate representing `333,422.06$` in unrealized revenue.
* **Device Gap:** Desktop users generally converted at a higher rate than mobile users, pointing to mobile checkout friction as a primary optimization opportunity.
* **A/B Test Result:** Variant checkout showed a `71.16%` relative lift over Control (`p = +15.04`).

## Dashboard Preview
![Funnel Dashboard](outputs/figures/funnel_dashboard.png)
![A/B Test Panel](outputs/figures/ab_test_panel.png)

## Project Structure
```text
ecommerce-clickstream-funnel/
├── app/
│   └── dashboard.py          # Interactive Streamlit dashboard
├── outputs/
│   └── figures/              # Dashboard screenshots
├── scripts/
│   ├── generate_data.py      # Generates ~60k+ clickstream events
│   ├── load_to_duckdb.py     # Loads CSV into DuckDB & runs data quality checks
│   ├── run_sql.py            # Executes SQL funnel queries
│   └── ab_test.py            # Runs two-proportion Z-test for A/B experiment
├── sql/
│   └── funnel_analysis.sql   # Core funnel, segmentation & abandonment queries
├── .gitignore
├── README.md
└── requirements.txt
