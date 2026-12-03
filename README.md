# Executive Retail Performance Dashboard

An interactive executive BI dashboard built with **Streamlit, Pandas, NumPy and Plotly**, using the public Sample Superstore retail dataset.

## Business objective
Monitor sales and profitability, compare regional and category performance, and identify discount-related profit risks.

## Dataset
- Source: [Sample Superstore CSV on GitHub](https://github.com/StephDacu/Superstore-Dataset)
- Downloaded automatically to `data/superstore.csv` on first app launch.
- Includes sales, profit, quantity, discount, category, segment and region.
- Loaded from a relative path and cached with `@st.cache_data`.

## Dashboard features
- Four sidebar filters: Region, Category, Customer Segment and Order Year.
- Five KPIs: Sales, Profit, Profit Margin, Orders and Customers.
- Interactive Plotly visuals: monthly trend, category comparison, regional performance, discount-profit relationship and sub-category treemap.
- Automated insights based on active filters.
- Filtered CSV download and data preview.
- Empty-state handling and custom dark theme.

## Project structure
```text
Executive_BI_Dashboard/
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
├── .streamlit/config.toml
└── data/README.md
```

## Run locally
Python 3.9+ recommended.

### Windows PowerShell
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
```
### macOS / Linux
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```
The first run needs internet access to download the CSV. After that, the app reads the local file.

## Deploy on Streamlit Community Cloud
1. Create a GitHub repository and upload the project.
2. Open [Streamlit Community Cloud](https://share.streamlit.io/) and sign in with GitHub.
3. Create an app, select the repository/branch, and set `app.py` as the main file.
4. Deploy and copy the public URL.
5. Replace the placeholder below with your URL.

**Live Dashboard:** _Paste your Streamlit URL here after deployment._

## Three actionable business recommendations
1. **Control discount exposure:** review high-discount transactions and sub-categories with negative profit; introduce approval thresholds for unusually deep discounts.
2. **Prioritize profitable growth:** compare profit alongside sales before allocating promotions or sales resources.
3. **Investigate underperformers:** drill into low-profit sub-categories and regions, then validate pricing, product costs and shipping economics.

## Suggested Conventional Commits
```text
chore: initialize executive BI dashboard
feat: add cached retail dataset loading
feat: add interactive KPI and Plotly analysis
feat: add automated insights and filtered CSV export
docs: add deployment guide and business recommendations
```

## Submission note
The live public URL must be generated after publishing through your own GitHub and Streamlit Community Cloud accounts.
