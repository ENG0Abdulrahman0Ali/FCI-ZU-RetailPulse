"""Matplotlib / Seaborn charts used by the Streamlit dashboard (Lecture 5)."""
import matplotlib.pyplot as plt
import inspect
import pandas as pd
import seaborn as sns

from analysis import monthly_revenue, sales_by_country, valid_sales


def line_chart(df):
    series = monthly_revenue(df)
    if series.empty:
        return None
    fig, ax = plt.subplots(figsize=(9, 3.5))
    ax.plot(series.index.astype(str), series.values, marker="o", linewidth=1.8)
    ax.set(title="Monthly Revenue", xlabel="Month", ylabel="Revenue (£)")
    ax.tick_params(axis="x", rotation=45)
    fig.tight_layout()
    return fig


def bar_chart(df):
    series = sales_by_country(df, n=8)
    if series.empty:
        return None
    fig, ax = plt.subplots(figsize=(8, 4))
    series.sort_values().plot.barh(ax=ax)
    ax.set(title="Top Countries by Revenue", xlabel="Revenue (£)", ylabel="")
    fig.tight_layout()
    return fig


def pie_chart(df):
    series = sales_by_country(df, n=6)
    if series.empty:
        return None
    all_revenue = valid_sales(df)["TotalSales"].sum()
    other = max(float(all_revenue - series.sum()), 0)
    if other > 0:
        series = pd.concat([series, pd.Series({"Other": other})])
    fig, ax = plt.subplots(figsize=(6.5, 4.5))
    wedges, _ = ax.pie(series.values, startangle=90)
    labels = [f"{name}: {value / series.sum():.1%}" for name, value in series.items()]
    ax.legend(wedges, labels, loc="center left", bbox_to_anchor=(1, .5), frameon=False)
    ax.axis("equal")
    ax.set_title("Revenue Share by Country")
    fig.tight_layout()
    return fig


def hist_chart(df):
    sales = valid_sales(df)
    if sales.empty:
        return None
    # Clip display at 99th percentile to keep outliers from flattening bars.
    limit = sales["Quantity"].quantile(.99)
    view = sales.loc[sales["Quantity"] <= limit, "Quantity"]
    fig, ax = plt.subplots(figsize=(7, 3.5))
    sns.histplot(view, bins=30, ax=ax)
    ax.set(title="Quantity Distribution (up to 99th percentile)", xlabel="Units")
    fig.tight_layout()
    return fig


def box_chart(df):
    sales = valid_sales(df)
    if sales.empty:
        return None
    view = sales["UnitPrice"]
    fig, ax = plt.subplots(figsize=(7, 3.5))
    orientation = {"orientation": "horizontal"} if "orientation" in inspect.signature(ax.boxplot).parameters else {"vert": False}
    ax.boxplot(view, **orientation)
    ax.set(title="Unit Price Box Plot (all valid sales)", xlabel="GBP", yticks=[])
    fig.tight_layout()
    return fig


def scatter_chart(df):
    sales = valid_sales(df)
    if sales.empty:
        return None
    subset = sales.sample(n=min(1200, len(sales)), random_state=42)
    # Zoom view only; all source records remain unchanged in SQL.
    subset = subset.loc[
        (subset["Quantity"] <= sales["Quantity"].quantile(.99)) &
        (subset["UnitPrice"] <= sales["UnitPrice"].quantile(.99))
    ]
    fig, ax = plt.subplots(figsize=(7, 3.5))
    sns.scatterplot(data=subset, x="UnitPrice", y="Quantity", alpha=.55, s=18, ax=ax)
    ax.set(title="Unit Price vs Quantity (sample and visual zoom)",
           xlabel="Unit Price (£)", ylabel="Quantity")
    fig.tight_layout()
    return fig


def heatmap_chart(df):
    sales = valid_sales(df)
    if len(sales) < 3:
        return None
    # Correlation is sensitive to extremes; report this limitation in the app.
    subset = sales[["Quantity", "UnitPrice", "TotalSales"]].sample(
        n=min(10000, len(sales)), random_state=42
    )
    correlation = subset.corr(numeric_only=True)
    if not correlation.notna().any().any():
        return None
    fig, ax = plt.subplots(figsize=(7, 3.5))
    sns.heatmap(correlation, annot=True, vmin=-1, vmax=1, cmap="coolwarm", ax=ax)
    ax.set_title("Correlation Heatmap (sample of valid sales)")
    fig.tight_layout()
    return fig


def area_chart(df):
    series = monthly_revenue(df)
    if series.empty:
        return None
    fig, ax = plt.subplots(figsize=(9, 3.5))
    ax.fill_between(range(len(series)), series.values, alpha=.4)
    ax.plot(range(len(series)), series.values)
    ax.set_xticks(range(len(series)), series.index.astype(str), rotation=45)
    ax.set(title="Monthly Revenue Area Chart", xlabel="Month", ylabel="GBP")
    fig.tight_layout()
    return fig
