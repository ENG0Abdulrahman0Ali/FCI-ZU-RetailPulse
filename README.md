# RetailPulse — Data Analysis Practical Project

**Faculty of Computers & Information, Zagazig University (FCI-ZU)**

Small university project applying concepts from **7 Data Analysis lectures**:
understand and preprocess data, calculate basic statistics, visualize distributions,
group and aggregate records, and compute simple empirical probabilities.

## Core requirement
A working dashboard that **accepts new sales transactions and saves them in SQL
Server**, with updated charts/KPIs after reading the saved data. This is **not**
only a static dashboard.

## Technology
- Python 3.11, Pandas, NumPy
- Matplotlib & Seaborn
- Streamlit (simple user interface)
- Microsoft SQL Server + `pyodbc`
- Git/GitHub

## Three pages
1. **Dashboard**: revenue, orders, items, customers, filters, sales charts.
2. **Data Management**: add a transaction, view data, edit a record; all changes
   are committed to SQL Server.
3. **Statistical Analysis**: cleaning diagnostics, descriptive statistics,
   skewness and excess kurtosis, histogram, box plot, scatter plot,
   grouping/aggregation and probability rules.

## Local setup (Windows)
1. Install **Python 3.11**, SQL Server Database Engine, **SSMS**, and
   **Microsoft ODBC Driver 18 for SQL Server**.
2. Clone this repo and open a terminal in its folder.
3. Create a virtual environment and install requirements:

   ```powershell
   py -3.11 -m venv .venv
   .venv\Scripts\activate
   python -m pip install -r requirements.txt
   ```
4. Open SSMS and connect to the local SQL Server instance.
5. Execute `sql/schema.sql` in SSMS, creating database
   `RetailPulseDB` and table `dbo.Sales`.
6. Copy `.env.example` to `.env`. In `.env`, set `SQL_SERVER`
   to the **exact server name from SSMS**, such as `localhost\SQLEXPRESS`
   or `YOURPC\SQLEXPRESS`. Keep `SQL_AUTH=windows` for Windows
   Authentication. **Never commit .env or send passwords to anyone.**
7. Get the original UCI Online Retail Excel dataset from
   https://archive.ics.uci.edu/dataset/352/online+retail
   and save it to `data/Online Retail.xlsx`.
8. Import a manageable reproducible sample once:

   ```powershell
   python seed_data.py --file "data/Online Retail.xlsx" --limit 8000
   ```

9. Start the application:

   ```powershell
   streamlit run app.py
   ```

If the database already has imported rows, the importer stops rather than
duplicating them. Don't run the full dataset import again without reviewing
the existing records.

## How the 7 lectures appear in the project

| Lecture | Examples |
|---|---|
| L1 — Introduction | KPIs and sales analytics questions |
| L2 — Data Understanding | `read_excel`, `head`, types, statistics |
| L3 — Data Preprocessing | missing values, potential duplicates, valid-sales filter |
| L4 — Skewness & Kurtosis | `skew()`, `kurt()` (excess kurtosis) |
| L5 — Visualization | Matplotlib / Seaborn plots |
| L6 — Aggregation | `groupby`, `sum`, `mean`, `count` |
| L7 — Probability | complement, addition, conditional and Bayes examples |

## Important data conventions
- Data source: **UCI Online Retail, 2010–2011**, a UK online retailer.
- `InvoiceNo` starting with `C` marks a cancellation.
- One invoice can have multiple product rows; probability is calculated using
  unique invoice numbers, not individual product lines.
- Revenue KPIs count rows with positive Quantity and UnitPrice and exclude
  cancelled invoices. This is a **simple gross-sales KPI**, not accounting profit.
- Blank CustomerIDs are allowed and not invented.
- Suspicious duplicates are **reported, not automatically deleted**. Real
  invoices may legitimately contain identical item lines.
- Dataset data uses `Source='dataset'`; new form records use `Source='manual'`.
- New demo records can be dated in 2026; date filtering makes that explicit.
- The sampled dataset is not representative of the full source for population
  estimates; probability figures are sample-level historical frequencies.

## Project layout

```text
app.py               Streamlit UI (3 pages)
database.py          SQL Server connection, insert, update, read
analysis.py          Pandas summaries and probability
seed_data.py         One-time sample dataset importer
sql/schema.sql       Database / table schema
data/README.md       Dataset source instructions
requirements.txt     Packages
.env.example         Safe connection template
.gitignore           Ignore secrets, virtual environment and dataset
README.md            Documentation
```

## Acceptance demo
1. Open Dashboard and record the current revenue and order count.
2. Open Data Management and add a positive-quantity sale.
3. Return to Dashboard and verify updated metrics.
4. Restart the application and verify the new sale is still stored.
5. Edit that record and verify its values change.
6. Open Statistical Analysis and demonstrate two plots, `groupby`, and a
   conditional probability calculation.

## Scope
This is a **local practical assignment**, not an enterprise application.
No authentication, machine learning, real-time deployment, or cloud hosting.

## Team
Maximum 4 students from the same section — add confirmed names before submission.

## Data attribution
UCI Machine Learning Repository — Online Retail dataset, Chen, Sain & Guo,
2012. Dataset page: https://archive.ics.uci.edu/dataset/352/online+retail

