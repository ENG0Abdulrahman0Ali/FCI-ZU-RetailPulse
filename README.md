<div align="center">

# 📊 RetailPulse
### Retail Sales Data Analysis & Dashboard

**Faculty of Computers & Information — Zagazig University | Data Analysis Practical Project**

A local, role-based application for exploring retail transactions, cleaning and transforming data for analysis, visualizing sales, and recording new transactions in Microsoft SQL Server.

![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-FF4B4B?logo=streamlit&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-Data%20Analysis-150458?logo=pandas&logoColor=white)
![SQL Server](https://img.shields.io/badge/Microsoft-SQL%20Server-CC2927)
![Dataset](https://img.shields.io/badge/Original%20Records-541%2C909-00897B)

</div>

---

## 📌 Project Overview

RetailPulse analyzes real retail transactions and provides a dashboard that can **save new data and reflect the changes**. The source is the **UCI Online Retail dataset (December 2010 – December 2011)**, containing 541,909 transaction-line records.

**Main objectives:**
- Examine the original data without silently overwriting missing values, cancellations or unusual sales.
- Demonstrate data cleaning, transformation, exploratory analysis and basic probability.
- Summarize trends and product/country performance using clear charts and Pandas grouping.
- Store new transactions permanently in **SQL Server** and refresh dashboard calculations.

> **Scope:** A local university Data Analysis system, not an enterprise ERP, a machine-learning model or an online commercial application.

## 🧭 Features & User Roles

| Role | Dashboard | Workflow & Quality | Charts & Statistics | Add/Edit Demo Sales |
|---|:---:|:---:|:---:|:---:|
| Admin | ✅ | ✅ | ✅ | ✅ |
| Analyst | ✅ | ✅ | ✅ | — |
| Viewer | ✅ | — | — | — |

- Local login with three different usernames and passwords.
- Passwords are stored as salted **PBKDF2-HMAC-SHA256 hashes**, outside GitHub.
- Admin changes are restricted to **manually added transactions**. Historical source records remain read-only in the application.
- The user system is designed for **local classroom demonstration**, not internet-exposed security. SQL Server is trusted under the Windows account running the application.

## 🔄 Data Analytics Workflow

```text
Original Online Retail.xlsx
          │
          ▼
1. Collection & Understanding  → Excel import / SQL Server / data types
          │
          ▼
2. Data Cleaning & Validation   → missing values / possible duplicates / IQR outliers
          │
          ▼
3. Transformation              → types / TotalSales / year & month / Min-Max example
          │
          ▼
4. Exploratory Data Analysis    → mean / median / mode / variance / skewness / kurtosis
          │
          ▼
5. Visualization                → line / bar / area / pie / histogram / box / scatter / heatmap
          │
          ▼
6. Grouping & Aggregation       → groupby / sum / mean / min / max / count
          │
          ▼
7. Probability                  → complement / addition / intersection / conditional / Bayes
          │
          ▼
Interactive Dashboard & Insights
```

**Important:** Database imports preserve all source rows. A **separate analytical view** filters cancelled or nonpositive-price/quantity lines for positive gross-sales calculations. Potential duplicate lines and outliers are flagged for inspection, not automatically deleted.

## 📈 Dashboard & Visualizations

- **KPIs:** Gross sales revenue (GBP), unique invoices, units sold, known customers.
- **Filters:** Country and invoice date range.
- **Charts:** Line, bar, area, pie, histogram, box plot, scatter, and correlation heatmap.
- **Statistical measures:** Mean, median, mode, variance, standard deviation, skewness, excess kurtosis.
- **Grouped summaries:** Sales by country and product.
- **Probability:** Historical invoice-level cancellation probabilities, not future predictions.

### Screenshots

Screenshots from the running local dashboard can be added to `docs/screenshots/` after the interface is verified.

## 🛠️ Technologies

| Layer | Tools |
|---|---|
| Language | Python 3.11 |
| Data processing | Pandas, NumPy |
| Charts | Matplotlib, Seaborn |
| Local interface | Streamlit |
| Data storage | Microsoft SQL Server Express |
| SQL connection | pyodbc, Microsoft ODBC Driver 18 |
| Editor and version control | VS Code, Git, GitHub |

## ▶️ Installation & Run (Windows)

**Requirements:** Python 3.11, SQL Server Express, SSMS, ODBC Driver 18. The historical dataset must already be loaded into `RetailPulseDB.dbo.Sales`.

1. Clone or update the repository:

```powershell
git clone https://github.com/ENG0Abdulrahman0Ali/FCI-ZU-RetailPulse.git
cd FCI-ZU-RetailPulse
```

If you already cloned it, just run `git pull --ff-only origin main` in your existing project directory.

2. Create or reuse a virtual environment and install dependencies:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

3. Create a local `.env` from `.env.example` **only if you do not already have one**:

```powershell
Copy-Item .env.example .env
```

Verify the SQL Server instance matches SSMS, for example:

```ini
SQL_SERVER=localhost\SQLEXPRESS
SQL_DATABASE=RetailPulseDB
SQL_DRIVER=ODBC Driver 18 for SQL Server
SQL_AUTH=windows
SQL_TRUST_SERVER_CERTIFICATE=yes
```

4. **Create the three local login accounts (once):**

```powershell
.\.venv\Scripts\python.exe setup_users.py
```

The setup prompts you privately for one Admin, one Analyst, and one Viewer account. Passwords are not displayed or committed.

5. **Start the app** by double-clicking `run.bat`, or run:

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Then open **http://localhost:8501** and sign in. Stop the app from the terminal using `Ctrl+C`.

### First-time database import only

If `dbo.Sales` has not been populated yet, execute `sql/schema.sql` in SSMS and run:

```powershell
.\.venv\Scripts\python.exe seed_data.py --file "data/Online Retail.xlsx"
```

This imports the full 541,909 source records in batches, supports an interrupted import, and prevents re-importing a completed dataset.

Verify with:

```sql
USE RetailPulseDB;
SELECT [Source], COUNT(*) AS TotalRecords
FROM dbo.Sales GROUP BY [Source];
```

**Do not import again if the original 541,909 records are already stored.**

## 📚 Connection to Data Analysis Lectures

| Lecture | Practical coverage |
|---|---|
| 1 — Data Analytics | Defining analysis questions and KPIs |
| 2 — Understanding Data | Data types, structure, DataFrame, initial exploration |
| 3 — Data Preprocessing | Missing values, duplicates, IQR outliers, transformations, scaling example |
| 4 — Skewness & Kurtosis | Descriptive statistics and distribution shape |
| 5 — Visualization | Matplotlib and Seaborn chart types |
| 6 — Grouping & Aggregation | `groupby()`, `agg()`, `sum()`, `mean()`, `min()`, `max()`, `count()` |
| 7 — Probability | Basic and conditional probability, complement, addition, Bayes |

## 📂 Repository Structure

```text
RetailPulse/
├── app.py                  # Streamlit UI and role-based pages
├── auth.py                 # Password verification and page permissions
├── setup_users.py          # One-time local account setup
├── analysis.py             # Pandas workflow and statistical calculations
├── charts.py               # Matplotlib and Seaborn visualizations
├── database.py             # SQL Server access and data management
├── seed_data.py            # Original dataset import (full file)
├── run.bat                 # One-click Windows launcher
├── requirements.txt
├── .env.example            # Non-secret configuration template
├── sql/
│   └── schema.sql
├── data/
│   └── README.md
└── README.md
```

Local `.env`, `.venv/` and `config/users.json` must not be uploaded. The workbook is tracked in this repository from its earlier import and its source is credited below.

## ✅ Basic Acceptance Checks

1. Launch the app and sign in with each of the three roles.
2. Confirm **Viewer** only sees Dashboard, while **Analyst** sees analysis but no sales editing.
3. With **Admin**, add a sale and verify it appears in SQL Server.
4. Check the updated dashboard KPIs, restart the application, and verify the saved record persists.
5. Edit a manually added record; confirm historical imported lines are not editable through the UI.
6. Visit Data Workflow, charts, grouping and probability screens.

## 📦 Dataset & Attribution

[Online Retail — UCI Machine Learning Repository](https://archive.ics.uci.edu/dataset/352/online+retail)

The dataset contains transactions from a UK-based online retailer (2010–2011).
`CustomerID` and `Description` can be missing. Negative quantities and prices
are preserved. Revenue is a filtered gross-sales measure, **not profit**.

---

<div align="center">

### 📊 Project Views

![Project Views](https://api.visitorbadge.io/api/visitors?path=github.com%2FENG0Abdulrahman0Ali%2FFCI-ZU-RetailPulse&style=flat&color=blueviolet&label=Project%20Views)

<sub>This third-party badge reflects image requests, not verified unique visitors or GitHub Traffic statistics. On a private repository it may be incomplete; the external badge provider can see the repository path.</sub>

**Maintained by [@ENG0Abdulrahman0Ali](https://github.com/ENG0Abdulrahman0Ali)**

</div>
