"""Import a reproducible UCI Online Retail sample into SQL Server.

Run once: python seed_data.py --file "data/Online Retail.xlsx" --limit 8000
"""
import argparse
from pathlib import Path
import pandas as pd
from database import db

REQUIRED = [
    "InvoiceNo", "StockCode", "Description", "Quantity",
    "InvoiceDate", "UnitPrice", "CustomerID", "Country",
]


def sample_dataset(path, limit):
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"Download the dataset to {path}")
    frame = pd.read_excel(path) if path.suffix.lower() in {".xls", ".xlsx"} else pd.read_csv(path)
    missing = set(REQUIRED) - set(frame.columns)
    if missing:
        raise ValueError(f"Missing required columns: {sorted(missing)}")
    frame = frame[REQUIRED].copy()
    frame["InvoiceDate"] = pd.to_datetime(frame["InvoiceDate"], errors="coerce")
    frame["UnitPrice"] = pd.to_numeric(frame["UnitPrice"], errors="coerce")
    frame["Quantity"] = pd.to_numeric(frame["Quantity"], errors="coerce")
    frame = frame.dropna(subset=["InvoiceNo", "StockCode", "Country", "InvoiceDate", "Quantity", "UnitPrice"])
    frame = frame[(frame["Quantity"] != 0) & (frame["UnitPrice"] >= 0)]
    frame["InvoiceNo"] = frame["InvoiceNo"].astype(str)
    frame["StockCode"] = frame["StockCode"].astype(str)
    # Keep cancellations in the sample; avoid selecting only regular orders.
    cancelled = frame["InvoiceNo"].str.upper().str.startswith("C")
    n_cancel = min(int(limit * 0.1), int(cancelled.sum()))
    n_other = min(limit - n_cancel, int((~cancelled).sum()))
    selected = pd.concat([
        frame.loc[cancelled].sample(n=n_cancel, random_state=42),
        frame.loc[~cancelled].sample(n=n_other, random_state=42),
    ]).sort_values("InvoiceDate")
    return selected


def import_rows(frame):
    tuples = []
    for row in frame.itertuples(index=False, name=None):
        invoice, stock, desc, qty, when, price, customer, country = row
        customer_text = None if pd.isna(customer) else str(int(customer)) if isinstance(customer, float) and customer.is_integer() else str(customer)
        tuples.append((
            str(invoice), str(stock), None if pd.isna(desc) else str(desc)[:255],
            int(qty), when.to_pydatetime() if hasattr(when, "to_pydatetime") else when,
            round(float(price), 2), customer_text, str(country),
        ))
    with db() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM dbo.Sales WHERE [Source] = N'dataset'")
        if cursor.fetchone()[0] > 0:
            raise RuntimeError("Dataset already imported; stopping to avoid duplicate import.")
        cursor.fast_executemany = True
        cursor.executemany(
            """INSERT INTO dbo.Sales (InvoiceNo, StockCode, Description,
               Quantity, InvoiceDate, UnitPrice, CustomerID, Country, [Source])
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, N'dataset')""",
            tuples,
        )
    print(f"Imported {len(tuples)} rows successfully.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--file", required=True, help="Path to downloaded UCI Excel or CSV")
    parser.add_argument("--limit", type=int, default=8000)
    args = parser.parse_args()
    if args.limit < 1:
        parser.error("--limit must be positive")
    import_rows(sample_dataset(args.file, args.limit))
