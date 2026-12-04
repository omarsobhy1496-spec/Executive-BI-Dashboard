📊 Executive Retail Performance Dashboard

An interactive Business Intelligence (BI) dashboard built with Python, Streamlit, and Plotly to analyze retail sales, profitability, discounting impact, and regional performance using the Sample Superstore dataset.

🌐 Live Public Application

Live Dashboard URL: https://executive-bi-dashboard-kivzxcu63wwrukzwagfeh8.streamlit.app

GitHub Repository: https://github.com/omarsobhy1496-spec/Executive-BI-Dashboard

✨ Key Features

Interactive Sidebar Filters: Filter dynamically across Region, Category, Customer Segment, and Ship Mode, complete with record counters, a one-click filter reset button, and graceful empty-state handling.

Executive KPI Snapshot: Tracks Total Sales ($2,297,201), Total Profit ($286,397), Profit Margin (12.5% vs. 12% target), Line Items (9,994 / 37,873 units), and Average Sale per Item ($229.86).

Automated Business Insights: Dynamically highlights the lowest-profit category, top revenue-generating region, underperforming sub-categories, and discount-to-profit correlation (-0.22).

Interactive Plotly Visuals:

Trend / Ranking View: Sales & Profit performance across Sub-Categories.

Comparison Charts: Grouped Category Sales vs. Profit comparison and horizontal Regional Performance bar chart.

Relationship & Drilldown: Discount vs. Profit bubble scatter plot and hierarchical Category/Sub-Category profitability Treemap.

Data Export: One-click download of the filtered dataset as a UTF-8 CSV file (filtered_superstore_data.csv).

📸 Dashboard Screenshots

1. Executive KPIs, Filters & Automated Insights

2. Performance Charts & Discount-Profit Analysis

3. Product Drilldown & Filtered Data Export

🎯 3 Actionable Business Recommendations

Restructure Pricing and Discount Policies for Tables and Furniture:

Finding: While Furniture generates substantial revenue, it contributes the lowest net profit among all categories ($18,451), dragged down heavily by Tables (-$17,725 net loss).

Action: Cap maximum allowable discounts on Tables and low-margin furniture items, bundle slow-moving furniture SKUs with higher-margin accessories, and renegotiate supplier or shipping costs for bulky items.

Introduce Discount Guardrails Across All Regions:

Finding: Discount levels exhibit a negative correlation with profit (-0.22), with high-discount transactions consistently clustering in negative-profit territory across segments.

Action: Implement tiered discount approval thresholds (e.g., requiring manager sign-off for discounts above 20%) and shift promotional budgets toward volume-based incentives rather than flat price cuts.

Scale High-Performing Assortment Strategies from the West Region:

Finding: The West region leads overall revenue ($725,458) while maintaining healthy profit margins compared to underperforming regions.

Action: Audit the product mix, customer segment targeting, and fulfillment modes (Ship Mode) driving conversion in the West, and replicate those promotional playbooks in lower-performing territories.

🛠️ Project Structure

Executive_BI_Dashboard/
├── .streamlit/
│   └── config.toml          # Custom dark theme configuration
├── data/
│   ├── README.md            # Dataset documentation
│   └── superstore.csv       # Clean retail dataset
├── screenshots/             # Dashboard screenshots for documentation
├── app.py                   # Main Streamlit BI application
├── requirements.txt         # Python dependencies
├── .gitignore               # Ignored local environments and cache files
└── README.md                # Project documentation, live link & recommendations


🚀 Run Locally

# 1. Create and activate virtual environment
python -m venv .venv
.venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Launch the Streamlit app
streamlit run app.py
