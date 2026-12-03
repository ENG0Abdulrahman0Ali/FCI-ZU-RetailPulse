# Dataset setup

Download the **UCI Online Retail** dataset from:
https://archive.ics.uci.edu/dataset/352/online+retail

Put the original `Online Retail.xlsx` in this `data/` folder. The raw file is
not committed. Run `python seed_data.py --file "data/Online Retail.xlsx" --limit 8000`
after creating `RetailPulseDB` in SQL Server.

The importer samples reproducibly across the historical records and includes
sales and cancellations. It does **not** replace blank CustomerID with a fake ID.
Imported rows are marked `Source='dataset'`. New form entries are marked
`Source='manual'` so users can distinguish historical and demonstration data.
