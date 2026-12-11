"""SQL Server data access; imported rows remain immutable from the UI."""
import os
from datetime import datetime
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from contextlib import contextmanager

import pandas as pd
import pyodbc
from dotenv import load_dotenv

load_dotenv()


def get_connection():
    server = os.getenv("SQL_SERVER", "").strip()
    database = os.getenv("SQL_DATABASE", "RetailPulseDB").strip()
    driver = os.getenv("SQL_DRIVER", "ODBC Driver 18 for SQL Server").strip()
    if not server:
        raise ValueError("Set SQL_SERVER in your local .env file.")
    parts = [
        f"DRIVER={{{driver}}}", f"SERVER={server}", f"DATABASE={database}",
        "Encrypt=yes",
        "TrustServerCertificate=" + os.getenv("SQL_TRUST_SERVER_CERTIFICATE", "yes"),
    ]
    if os.getenv("SQL_AUTH", "windows").lower() == "windows":
        parts.append("Trusted_Connection=yes")
    else:
        username = os.getenv("SQL_USERNAME", "")
        password = os.getenv("SQL_PASSWORD", "")
        if not username or not password:
            raise ValueError("Set SQL_USERNAME and SQL_PASSWORD in .env.")
        parts += [f"UID={username}", f"PWD={password}"]
    return pyodbc.connect(";".join(parts), timeout=15)


@contextmanager
def db():
    connection = get_connection()
    try:
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def load_sales():
    """Read current stored dataset. The Streamlit app caches this call."""
    with db() as connection:
        return pd.read_sql_query("""
            SELECT SaleID, InvoiceNo, StockCode, Description, Quantity,
                   InvoiceDate, UnitPrice, CustomerID, Country, [Source]
            FROM dbo.Sales
            ORDER BY SaleID
        """, connection)


def load_manual_sales(limit=250):
    """Only demo/manual entries can be edited in the UI."""
    with db() as connection:
        cursor = connection.cursor()
        cursor.execute("""
            SELECT TOP (?) SaleID, InvoiceNo, StockCode, Description,
                   Quantity, InvoiceDate, UnitPrice, CustomerID, Country
            FROM dbo.Sales
            WHERE [Source] = N'manual'
            ORDER BY SaleID DESC
        """, int(limit))
        columns = [column[0] for column in cursor.description]
        rows = cursor.fetchall()
    return pd.DataFrame.from_records(rows, columns=columns)


def require_admin(role):
    if role != "admin":
        raise PermissionError("Only Admin may change sales records.")


def validate_sale(description, quantity, price, country):
    """Validate before opening SQL; widget limits alone are not authorization."""
    if not isinstance(description, str) or not isinstance(country, str):
        raise ValueError("Description and country must be text.")
    description, country = description.strip(), country.strip()
    if not country or len(country) > 80 or len(description) > 255:
        raise ValueError("Country is required (80 characters max); description allows 255 characters.")
    try:
        units, amount = Decimal(str(quantity)), Decimal(str(price))
        if not units.is_finite() or units != units.to_integral_value() or not 1 <= units <= 2147483647:
            raise ValueError("Quantity must be a positive whole number within SQL INT range.")
        if not amount.is_finite() or not 0 < amount < Decimal("1000000000000"):
            raise ValueError("Price must be a positive finite amount within SQL DECIMAL range.")
        amount = amount.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        if not 0 < amount < Decimal("1000000000000"):
            raise ValueError("Price must round to at least 0.01 and fit the SQL column.")
    except InvalidOperation as error:
        raise ValueError("Quantity and price must be valid numbers.") from error
    return description or None, int(units), amount, country


def add_sale(invoice, stock, description, quantity, when, price, customer, country, *, actor_role):
    require_admin(actor_role)
    description, quantity, price, country = validate_sale(description, quantity, price, country)
    if not all(isinstance(value, str) for value in (invoice, stock, customer)):
        raise ValueError("Invoice, stock code and customer ID must be text.")
    invoice, stock, customer = invoice.strip(), stock.strip(), customer.strip()
    if not invoice or not stock or max(len(invoice), len(stock), len(customer)) > 30:
        raise ValueError("Invoice and stock code are required; IDs allow 30 characters.")
    if invoice.upper().startswith("C"):
        raise ValueError("A positive manual sale cannot use a cancellation invoice number.")
    if not isinstance(when, datetime) or pd.isna(when) or when.tzinfo is not None:
        raise ValueError("Invoice date must be a valid local date and time.")
    with db() as connection:
        connection.cursor().execute("""
            INSERT INTO dbo.Sales
            (InvoiceNo, StockCode, Description, Quantity, InvoiceDate,
             UnitPrice, CustomerID, Country, [Source])
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, N'manual')
        """, invoice, stock, description, quantity, when, price,
            customer or None, country)


def update_sale(sale_id, description, quantity, price, country, *, actor_role):
    require_admin(actor_role)
    description, quantity, price, country = validate_sale(description, quantity, price, country)
    try:
        identifier = Decimal(str(sale_id))
        if not identifier.is_finite() or identifier != identifier.to_integral_value() or not 1 <= identifier <= 2147483647:
            raise ValueError("Sale ID must be a positive whole number.")
    except InvalidOperation as error:
        raise ValueError("Sale ID must be a positive whole number.") from error
    with db() as connection:
        cursor = connection.cursor()
        cursor.execute("""
            UPDATE dbo.Sales SET Description=?, Quantity=?, UnitPrice=?, Country=?
            WHERE SaleID=? AND [Source]=N'manual'
        """, description, quantity, price, country, int(identifier))
        if cursor.rowcount != 1:
            raise ValueError("Manual sale not found; original dataset is read-only.")
