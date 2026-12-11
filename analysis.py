"""Data Analysis: inspection, preprocessing, EDA, grouping and probability.

The original SQL Server records are never overwritten by these calculations.
Use valid_sales() to obtain a separate positive-sales analytical view.
"""
import numpy as np
import pandas as pd

DATA_COLUMNS = [
    "InvoiceNo", "StockCode", "Description", "Quantity", "InvoiceDate",
    "UnitPrice", "CustomerID", "Country",
]


def prepare(df):
    """Stage 1-3: preserve raw records; convert types and derive useful fields."""
    frame = df.copy()
    if frame.empty:
        frame = frame.reindex(columns=list(dict.fromkeys([*frame.columns, *DATA_COLUMNS])))
    frame["InvoiceDate"] = pd.to_datetime(frame["InvoiceDate"], errors="coerce", format="mixed")
    frame["Quantity"] = pd.to_numeric(frame["Quantity"], errors="coerce")
    frame["UnitPrice"] = pd.to_numeric(frame["UnitPrice"], errors="coerce")
    frame["Country"] = frame["Country"].fillna("Unknown")
    frame["Cancelled"] = frame["InvoiceNo"].astype(str).str.upper().str.startswith("C")
    frame["TotalSales"] = frame["Quantity"] * frame["UnitPrice"]
    frame["InvoiceMonth"] = frame["InvoiceDate"].dt.to_period("M").astype(str)
    frame["InvoiceYear"] = frame["InvoiceDate"].dt.year
    return frame


def valid_sales(df):
    """Separate analysis view: exclude cancellations, nonpositive prices/units."""
    if df.empty:
        return df.copy()
    return df.loc[
        (~df["Cancelled"]) & (df["Quantity"] > 0) &
        (df["UnitPrice"] > 0) & df["InvoiceDate"].notna() &
        np.isfinite(df["Quantity"]) & np.isfinite(df["UnitPrice"]) &
        np.isfinite(df["TotalSales"])
    ].copy()


def data_quality(df):
    """Stage 2 data quality checks. Duplicate-looking rows are only flagged."""
    if df.empty:
        return {}
    key = [column for column in DATA_COLUMNS if column in df.columns]
    duplicates = int(df.duplicated(subset=key).sum())
    return {
        "Rows in SQL Server": len(df),
        "Missing CustomerID": int(df["CustomerID"].isna().sum()),
        "Missing Description": int(df["Description"].isna().sum()),
        "Duplicate-looking lines": duplicates,
        "Cancellation lines": int(df["Cancelled"].sum()),
        "Nonpositive quantities": int((df["Quantity"] <= 0).sum()),
        "Nonpositive prices": int((df["UnitPrice"] <= 0).sum()),
        "Missing or invalid dates": int(df["InvoiceDate"].isna().sum()),
        "Missing or nonfinite quantities": int((~np.isfinite(df["Quantity"])).sum()),
        "Missing or nonfinite prices": int((~np.isfinite(df["UnitPrice"])).sum()),
        "Rows in sales view": len(valid_sales(df)),
    }


def outlier_summary(df, field="Quantity"):
    """IQR is diagnostic; never remove possible legitimate bulk orders."""
    values = pd.to_numeric(df[field], errors="coerce").replace([np.inf, -np.inf], np.nan).dropna()
    if values.empty:
        return {}
    q1, q3 = values.quantile([0.25, 0.75])
    iqr = q3 - q1
    lower, upper = q1 - 1.5 * iqr, q3 + 1.5 * iqr
    return {
        "Q1": float(q1), "Q3": float(q3), "IQR": float(iqr),
        "Lower Bound": float(lower), "Upper Bound": float(upper),
        "Flagged Rows": int(((values < lower) | (values > upper)).sum()),
    }


def scaled_preview(df, field="Quantity", n=10):
    """Min-max transformation demonstration on a preview, not stored in SQL."""
    s = pd.to_numeric(df[field], errors="coerce").replace([np.inf, -np.inf], np.nan).dropna()
    if s.empty:
        return pd.DataFrame(columns=[field, "MinMaxScaled"])
    minimum, maximum = s.min(), s.max()
    sample = s.head(n)
    scaled = (sample - minimum) / (maximum - minimum) if maximum > minimum else sample * 0
    return pd.DataFrame({field: sample.values, "MinMaxScaled": scaled.values})


def kpis(df):
    sales = valid_sales(df)
    return {
        "revenue": float(sales["TotalSales"].sum()) if not sales.empty else 0.0,
        "orders": int(sales["InvoiceNo"].nunique()) if not sales.empty else 0,
        "units": int(sales["Quantity"].sum()) if not sales.empty else 0,
        "customers": int(sales["CustomerID"].nunique()) if not sales.empty else 0,
    }


def monthly_revenue(df):
    sales = valid_sales(df)
    if sales.empty:
        return pd.Series(dtype=float)
    return (sales.groupby(sales["InvoiceDate"].dt.to_period("M"))
            ["TotalSales"].sum().sort_index())


def top_products(df, n=10):
    sales = valid_sales(df)
    if sales.empty:
        return pd.Series(dtype=float)
    return (sales.groupby("Description", dropna=False)["TotalSales"]
            .sum().sort_values(ascending=False).head(n))


def sales_by_country(df, n=10):
    sales = valid_sales(df)
    if sales.empty:
        return pd.Series(dtype=float)
    return (sales.groupby("Country")["TotalSales"]
            .sum().sort_values(ascending=False).head(n))


def country_aggregation(df):
    sales = valid_sales(df)
    if sales.empty:
        return pd.DataFrame(columns=["Revenue", "Avg Quantity", "Min Price", "Max Price", "Lines"])
    return (sales.groupby("Country").agg(
        Revenue=("TotalSales", "sum"),
        **{"Avg Quantity": ("Quantity", "mean"),
           "Min Price": ("UnitPrice", "min"),
           "Max Price": ("UnitPrice", "max"),
           "Lines": ("Quantity", "count")}
    ).sort_values("Revenue", ascending=False))


def product_aggregation(df):
    sales = valid_sales(df)
    if sales.empty:
        return pd.DataFrame(columns=["Revenue", "Units", "Orders"])
    return (sales.groupby("Description", dropna=False).agg(
        Revenue=("TotalSales", "sum"),
        Units=("Quantity", "sum"),
        Orders=("InvoiceNo", "nunique"),
    ).sort_values("Revenue", ascending=False))


def statistical_summary(df):
    sales = valid_sales(df)
    if sales.empty:
        return {}
    q = sales["Quantity"]
    return {
        "Mean Quantity": float(q.mean()),
        "Median Quantity": float(q.median()),
        "Mode Quantity": float(q.mode().iat[0]) if not q.mode().empty else np.nan,
        "Min Quantity": float(q.min()),
        "Max Quantity": float(q.max()),
        "Variance Quantity": float(q.var()) if len(q) > 1 else np.nan,
        "Std Quantity": float(q.std()) if len(q) > 1 else np.nan,
        "Skewness Quantity": float(q.skew()) if len(q) > 2 else np.nan,
        "Excess Kurtosis Quantity": float(q.kurt()) if len(q) > 3 else np.nan,
    }


def probability_table(df, country="United Kingdom"):
    """Lecture 7: historical probabilities measured at unique-invoice level."""
    if df.empty:
        return {}
    invoices = (df.groupby("InvoiceNo", as_index=False)
                  .agg(Country=("Country", "first"),
                       Cancelled=("Cancelled", "max")))
    if invoices.empty:
        return {}
    a = invoices["Cancelled"]
    b = invoices["Country"].eq(country)
    p_a, p_b = float(a.mean()), float(b.mean())
    p_ab = float((a & b).mean())
    return {
        "P(Cancelled)": p_a,
        "P(Not Cancelled)": 1.0 - p_a,
        f"P({country})": p_b,
        f"P(Cancelled AND {country})": p_ab,
        f"P(Cancelled OR {country})": p_a + p_b - p_ab,
        f"P(Cancelled | {country})": p_ab / p_b if p_b else np.nan,
        f"P({country} | Cancelled)": p_ab / p_a if p_a else np.nan,
        "P(Cancelled) x P(Country), if independent": p_a * p_b,
    }
