"""SQL Server data access; imported rows remain immutable from the UI."""
import os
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
        cursor = connection.cursor()
        cursor.execute("""
            SELECT SaleID, InvoiceNo, StockCode, Description, Quantity,
                   InvoiceDate, UnitPrice, CustomerID, Country, [Source]
            FROM dbo.Sales
            ORDER BY SaleID
        """)
        columns = [column[0] for column in cursor.description]
        rows = cursor.fetchall()
    return pd.DataFrame.from_records(rows, columns=columns)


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


def add_sale(invoice, stock, description, quantity, when, price, customer, country, *, actor_role):
    require_admin(actor_role)
    if not invoice.strip() or not stock.strip() or not country.strip():
        raise ValueError("Invoice number, stock code and country are required.")
    if int(quantity) <= 0 or float(price) <= 0:
        raise ValueError("Quantity and price must both be positive.")
    if len(invoice) > 30 or len(stock) > 30 or len(description) > 255 or len(country) > 80:
        raise ValueError("A field is longer than its SQL Server column limit.")
    with db() as connection:
        connection.cursor().execute("""
            INSERT INTO dbo.Sales
            (InvoiceNo, StockCode, Description, Quantity, InvoiceDate,
             UnitPrice, CustomerID, Country, [Source])
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, N'manual')
        """, invoice.strip(), stock.strip(), description.strip() or None,
            int(quantity), when, round(float(price), 2),
            customer.strip() or None, country.strip())


def update_sale(sale_id, description, quantity, price, country, *, actor_role):
    require_admin(actor_role)
    if int(quantity) <= 0 or float(price) <= 0 or not country.strip():
        raise ValueError("Quantity and price must be positive; country is required.")
    with db() as connection:
        cursor = connection.cursor()
        cursor.execute("""
            UPDATE dbo.Sales SET Description=?, Quantity=?, UnitPrice=?, Country=?
            WHERE SaleID=? AND [Source]=N'manual'
        """, description.strip() or None, int(quantity),
                       round(float(price), 2), country.strip(), int(sale_id))
        if cursor.rowcount != 1:
            raise ValueError("Manual sale not found; original dataset is read-only.")
