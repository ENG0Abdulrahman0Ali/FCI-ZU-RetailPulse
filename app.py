"""RetailPulse — classroom sales analysis app with three local user roles."""
from datetime import datetime
import inspect
import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

from auth import USERS_PATH, allowed_pages, authenticate, load_users
from database import load_sales, load_manual_sales, add_sale, update_sale
from analysis import (
    prepare, valid_sales, kpis, data_quality, outlier_summary, scaled_preview,
    statistical_summary, probability_table, country_aggregation,
    product_aggregation, monthly_revenue, top_products,
)
from charts import (
    line_chart, bar_chart, pie_chart, area_chart,
    hist_chart, box_chart, scatter_chart, heatmap_chart,
)

st.set_page_config(page_title="RetailPulse", page_icon="📊", layout="wide")


@st.cache_data(ttl=90, max_entries=1, show_spinner="Loading sales data from SQL Server...")
def load_data():
    return prepare(load_sales())


def draw(chart_function, frame):
    fig = chart_function(frame)
    if fig is None:
        st.info("No suitable records for this chart.")
        return
    options = {}
    if "alt" in inspect.signature(st.pyplot).parameters:
        options["alt"] = fig.axes[0].get_title() + "; positive gross sales view, not profit."
    try:
        st.pyplot(fig, clear_figure=True, **options)
    finally:
        plt.close(fig)


def login_screen():
    st.title("RetailPulse")
    st.caption("Sales Data Analysis System | FCI-ZU")
    if not USERS_PATH.is_file() or not load_users():
        st.warning("Local accounts are missing or unreadable. Ask the administrator to check config/users.json or run setup.")
        st.code(r".\.venv\Scripts\python.exe setup_users.py", language="powershell")
        st.caption("Run this command once in VS Code Terminal to create the three local accounts.")
        st.stop()

    left, center, right = st.columns([1, 1.3, 1])
    with center:
        st.subheader("Sign In")
        with st.form("login_form"):
            username = st.text_input("Username", autocomplete="username")
            password = st.text_input("Password", type="password", autocomplete="current-password")
            submitted = st.form_submit_button("Log In", type="primary")
        if submitted:
            account = authenticate(username, password)
            if account:
                st.session_state["account"] = account
                st.rerun()
            else:
                st.error("Incorrect username or password.")
    st.stop()


if "account" not in st.session_state:
    login_screen()

account = st.session_state["account"]
if not isinstance(account, dict):
    del st.session_state["account"]
    st.rerun()
role = account.get("role")
username = account.get("username")
# Revalidate against the server's local accounts on each rerun.
stored_user = load_users().get(username)
if (role not in ("admin", "analyst", "viewer")
        or not isinstance(stored_user, dict)
        or stored_user.get("role") != role):
    del st.session_state["account"]
    st.rerun()

st.sidebar.title("📊 RetailPulse")
st.sidebar.caption(f"Signed in: {username}")
st.sidebar.caption(f"Role: {role.title()}")
if st.sidebar.button("Log Out"):
    del st.session_state["account"]
    st.rerun()

pages = allowed_pages(role)
page = st.sidebar.radio("Navigation", pages)
if page not in pages:
    st.error("You do not have permission to open this page.")
    st.stop()

st.title(page)
st.caption("Data Analysis practical project | SQL Server + Python + Pandas")

try:
    raw = load_data()
except Exception:
    st.error("Unable to read RetailPulseDB. Check SQL Server and your local .env settings.")
    st.stop()

st.sidebar.caption(f"SQL Server records: {len(raw):,}")


def dashboard():
    if raw.empty:
        st.warning("No records yet. Ask Admin to import the dataset or add a sale.")
        return
    country_list = sorted(raw["Country"].dropna().astype(str).unique().tolist())
    selected_countries = st.multiselect("Filter by Country", country_list, default=country_list)
    filtered = raw.loc[raw["Country"].isin(selected_countries)].copy()

    dates = raw["InvoiceDate"].dropna()
    if not dates.empty:
        minimum, maximum = dates.min().date(), dates.max().date()
        chosen = st.date_input(
            "Invoice Date Range", value=(minimum, maximum),
            min_value=minimum, max_value=maximum
        )
        if isinstance(chosen, (tuple, list)) and len(chosen) == 2:
            start = pd.Timestamp(chosen[0])
            end = pd.Timestamp(chosen[1]) + pd.Timedelta(days=1)
            filtered = filtered.loc[(filtered["InvoiceDate"] >= start) & (filtered["InvoiceDate"] < end)]
        else:
            st.info("Select both start and end dates to apply the date filter.")
            return

    metrics = kpis(filtered)
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Gross Sales (£)", f"£{metrics['revenue']:,.2f}")
    c2.metric("Unique Invoices", f"{metrics['orders']:,}")
    c3.metric("Units Sold", f"{metrics['units']:,}")
    c4.metric("Known Customers", f"{metrics['customers']:,}")
    st.caption("Gross sales excludes cancellations, nonpositive prices and quantities. This is not profit.")

    l, r = st.columns(2)
    with l:
        draw(line_chart, filtered)
    with r:
        draw(bar_chart, filtered)
    l, r = st.columns(2)
    with l:
        draw(pie_chart, filtered)
    with r:
        st.subheader("Top Products")
        products = top_products(filtered, 10)
        if not products.empty:
            st.dataframe(products.rename("Revenue (£)").reset_index(),
                         hide_index=True)
        else:
            st.info("No sales in this selection.")
    st.caption("Historical dataset: 2010–2011. New manual transactions have their own dates and Source='manual'.")


def data_workflow():
    if raw.empty:
        st.warning("No data loaded.")
        return
    st.markdown("**Data flow:** Collection → Understanding → Cleaning → Transformation → EDA → Visualization → Aggregation → Probability → Dashboard")
    st.subheader("1. Data Collection & Understanding (Lectures 1–2)")
    a, b, c = st.columns(3)
    a.metric("SQL Rows", f"{len(raw):,}")
    b.metric("Unique Invoices", f"{raw['InvoiceNo'].nunique():,}")
    c.metric("Columns in Source", 8)
    st.dataframe(raw[["InvoiceNo", "StockCode", "Description", "Quantity",
                      "InvoiceDate", "UnitPrice", "CustomerID", "Country"]].head(12),
                 hide_index=True)
    st.caption("Data is read from the stored UCI Online Retail source and manual transactions.")

    st.subheader("2. Data Cleaning / Quality Checks (Lecture 3)")
    quality = data_quality(raw)
    st.dataframe(pd.DataFrame(quality.items(), columns=["Check", "Count"]),
                 hide_index=True)
    st.info("Missing CustomerID and Description are retained as NULL. Duplicate-looking lines and outliers are flagged, not automatically deleted. Cancellations and invalid sales are excluded only from the separate sales view.")

    st.subheader("3. Data Transformation (Lecture 3)")
    st.markdown("Convert data types, calculate `TotalSales = Quantity × UnitPrice`, extract `InvoiceYear` and `InvoiceMonth`, and flag cancelled invoices.")
    st.dataframe(raw[["InvoiceNo", "Quantity", "UnitPrice", "TotalSales",
                      "InvoiceYear", "InvoiceMonth", "Cancelled"]].head(12),
                 hide_index=True)
    st.markdown("**Min-Max Scaling — demonstration (not saved to database)**")
    st.dataframe(scaled_preview(valid_sales(raw), n=8), hide_index=True)
    st.caption("The sales data remains unchanged in SQL Server. Scaling illustrates a lecture technique, not a required step for revenue calculations.")

    st.subheader("4. Outlier Detection & EDA (Lectures 3–4)")
    report = outlier_summary(valid_sales(raw))
    if report:
        st.dataframe(pd.DataFrame(report.items(), columns=["IQR Metric", "Value"]),
                     hide_index=True)
        st.caption("IQR flags unusual quantities; genuine bulk orders are not automatically removed.")
    st.markdown("Continue to **Visualizations** for plots and **Statistics & Probability** for measures and grouping.")


def visualization_page():
    if valid_sales(raw).empty:
        st.warning("No valid sales available for visualization.")
        return
    st.caption("Matplotlib + Seaborn | All stored dates and countries; Dashboard filters apply only to Dashboard.")
    group = st.selectbox("Chart Category", [
        "Trends & Comparisons", "Distributions & Outliers",
        "Relationships & Correlation"
    ])
    l, r = st.columns(2)
    if group == "Trends & Comparisons":
        with l:
            draw(line_chart, raw)
            draw(area_chart, raw)
        with r:
            draw(bar_chart, raw)
            draw(pie_chart, raw)
    elif group == "Distributions & Outliers":
        with l:
            draw(hist_chart, raw)
        with r:
            draw(box_chart, raw)
        st.caption("Histogram displays quantities up to their 99th percentile. The box plot uses all valid prices, including outliers. Neither changes SQL records.")
    else:
        with l:
            draw(scatter_chart, raw)
        with r:
            draw(heatmap_chart, raw)
        st.caption("Scatter uses a reproducible sample and visual zoom. Correlation uses up to 10,000 records and can be affected by extreme values.")


def stats_probability_page():
    if raw.empty:
        st.warning("No records found.")
        return
    st.subheader("Descriptive Statistics (Lectures 2 & 4)")
    metrics = statistical_summary(raw)
    if metrics:
        st.dataframe(pd.DataFrame(metrics.items(), columns=["Measure", "Value"]),
                     hide_index=True)
    st.caption("Positive skewness indicates a longer right tail. Pandas kurt() reports excess kurtosis (normal distribution ≈ 0).")

    st.subheader("GroupBy & Aggregation (Lecture 6)")
    agg_mode = st.radio("Group By", ["Country", "Product"], horizontal=True)
    if agg_mode == "Country":
        st.dataframe(country_aggregation(raw).head(20))
    else:
        st.dataframe(product_aggregation(raw).head(20))
    st.caption("Aggregation uses sum, mean, min, max, count, and unique invoice counts.")

    st.subheader("Probability (Lecture 7)")
    country = st.selectbox("Country for Conditional Probability",
                           sorted(raw["Country"].dropna().unique()))
    probs = probability_table(raw, country)
    if probs:
        st.dataframe(pd.DataFrame(probs.items(), columns=["Event", "Probability"]),
                     hide_index=True)
    st.markdown(
        "**A = Invoice cancelled, B = Invoice from chosen country.** "
        "Addition: P(A or B) = P(A) + P(B) − P(A and B). "
        "Conditional: P(A|B) = P(A and B) / P(B). "
        "Bayes: P(B|A) = P(A|B)×P(B)/P(A)."
    )
    st.caption("Empirical frequencies from unique invoices, not predictions. The independence product is a comparison, not an assumption.")


def sales_management():
    if role != "admin":
        st.error("Admin access required.")
        st.stop()

    if "sale_notice" in st.session_state:
        st.success(st.session_state.pop("sale_notice"))

    st.subheader("Add New Sales Record")
    with st.form("new_sale", clear_on_submit=True):
        left, right = st.columns(2)
        with left:
            stock = st.text_input("Stock Code", "DEMO-001")
            quantity = st.number_input("Quantity", min_value=1, step=1, value=1)
            country = st.text_input("Country", "United Kingdom")
            date = st.date_input("Invoice Date", datetime.now().date())
        with right:
            description = st.text_input("Description", "Demo Product")
            price = st.number_input("Unit Price (£)", min_value=0.01, step=0.5, value=10.0)
            customer = st.text_input("Customer ID (optional)")
            time = st.time_input("Invoice Time", datetime.now().time().replace(microsecond=0))
        if st.form_submit_button("Save Sale", type="primary"):
            try:
                invoice = "MAN-" + datetime.now().strftime("%Y%m%d%H%M%S%f")
                add_sale(invoice, stock, description, quantity,
                         datetime.combine(date, time), price, customer, country,
                         actor_role=role)
                load_data.clear()
                st.session_state["sale_notice"] = "New record saved in SQL Server. Dashboard data refreshed."
                st.rerun()
            except (ValueError, PermissionError) as error:
                st.error(str(error))
            except Exception:
                st.error("Sale could not be saved. Ask the administrator to check the SQL connection.")

    st.subheader("Edit Saved Manual Entries")
    st.caption("Historical imported rows are read-only to preserve the original dataset.")
    try:
        manual = load_manual_sales(250)
    except Exception:
        st.error("Manual entries could not be loaded. Check the SQL connection and try again.")
        return
    if manual.empty:
        st.info("No manually entered records yet.")
        return
    st.dataframe(manual.head(25), hide_index=True)
    id_to_row = {int(item["SaleID"]): item for _, item in manual.iterrows()}
    chosen_id = st.selectbox("Select Manual SaleID", list(id_to_row))
    item = id_to_row[chosen_id]
    with st.form(f"edit_manual_{chosen_id}"):
        description = st.text_input("Description", value=str(item["Description"] or ""))
        quantity = st.number_input("Quantity", min_value=1, value=int(item["Quantity"]))
        price = st.number_input("Unit Price (£)", min_value=0.01,
                                value=max(float(item["UnitPrice"]), .01))
        country = st.text_input("Country", value=str(item["Country"]))
        if st.form_submit_button("Save Changes"):
            try:
                update_sale(chosen_id, description, quantity, price, country, actor_role=role)
                load_data.clear()
                st.session_state["sale_notice"] = "Changes saved to SQL Server. Dashboard data refreshed."
                st.rerun()
            except (ValueError, PermissionError) as error:
                st.error(str(error))
            except Exception:
                st.error("Changes could not be saved. Ask the administrator to check the SQL connection.")


if page == "Dashboard":
    dashboard()
elif page == "Data Workflow":
    data_workflow()
elif page == "Visualizations":
    visualization_page()
elif page == "Statistics & Probability":
    stats_probability_page()
elif page == "Sales Management" and role == "admin":
    sales_management()
else:
    st.error("Access denied.")
