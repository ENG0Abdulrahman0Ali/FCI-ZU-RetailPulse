"""Focused unit tests; they do not require the local SQL Server instance."""
import unittest

import pandas as pd

from analysis import (
    prepare, valid_sales, kpis, data_quality, country_aggregation,
    outlier_summary, probability_table, statistical_summary, scaled_preview,
)
from auth import make_password_record, verify_password, allowed_pages
from database import require_admin


class RetailPulseAnalysisTests(unittest.TestCase):
    def setUp(self):
        self.rows = pd.DataFrame([
            ["100", "A", "Pen", 2, "2011-01-01", 4.0, "1", "United Kingdom"],
            ["100", "B", "Book", 1, "2011-01-01", 8.0, "1", "United Kingdom"],
            ["C200", "A", "Pen", -1, "2011-01-02", 4.0, "1", "United Kingdom"],
            ["300", "C", None, 3, "2011-02-01", 5.0, None, "France"],
        ], columns=[
            "InvoiceNo", "StockCode", "Description", "Quantity",
            "InvoiceDate", "UnitPrice", "CustomerID", "Country",
        ])
        self.frame = prepare(self.rows)

    def test_preparation_preserves_all_rows(self):
        self.assertEqual(len(self.frame), 4)
        self.assertEqual(int(self.frame["Cancelled"].sum()), 1)
        self.assertEqual(self.frame["TotalSales"].iloc[0], 8.0)

    def test_valid_sales_and_kpis(self):
        self.assertEqual(len(valid_sales(self.frame)), 3)
        metrics = kpis(self.frame)
        self.assertEqual(metrics["revenue"], 31.0)
        self.assertEqual(metrics["orders"], 2)
        self.assertEqual(metrics["units"], 6)
        self.assertEqual(metrics["customers"], 1)

    def test_quality_and_outlier(self):
        quality = data_quality(self.frame)
        self.assertEqual(quality["Missing CustomerID"], 1)
        self.assertEqual(quality["Missing Description"], 1)
        self.assertEqual(quality["Cancellation lines"], 1)
        self.assertEqual(quality["Rows in sales view"], 3)
        self.assertIn("IQR", outlier_summary(valid_sales(self.frame)))

    def test_grouping(self):
        agg = country_aggregation(self.frame)
        self.assertEqual(agg.loc["France", "Revenue"], 15.0)
        self.assertEqual(agg.loc["United Kingdom", "Revenue"], 16.0)

    def test_probability_is_invoice_level(self):
        p = probability_table(self.frame, "United Kingdom")
        self.assertAlmostEqual(p["P(Cancelled)"], 1 / 3)
        self.assertAlmostEqual(p["P(Cancelled | United Kingdom)"], 1 / 2)
        self.assertAlmostEqual(p["P(United Kingdom | Cancelled)"], 1.0)

    def test_statistics_and_scaling(self):
        self.assertIn("Skewness Quantity", statistical_summary(self.frame))
        scaled = scaled_preview(valid_sales(self.frame))
        self.assertEqual(float(scaled["MinMaxScaled"].min()), 0.0)
        self.assertEqual(float(scaled["MinMaxScaled"].max()), 1.0)


class RetailPulseSecurityTests(unittest.TestCase):
    def test_password_hash(self):
        credential = make_password_record("A_Strong_Local_Password")
        self.assertTrue(verify_password("A_Strong_Local_Password", credential))
        self.assertFalse(verify_password("wrong-password", credential))
        self.assertNotIn("A_Strong_Local_Password", str(credential))

    def test_role_pages(self):
        self.assertEqual(allowed_pages("viewer"), ["Dashboard"])
        self.assertNotIn("Sales Management", allowed_pages("analyst"))
        self.assertIn("Sales Management", allowed_pages("admin"))

    def test_database_rejects_non_admin_edits(self):
        with self.assertRaises(PermissionError):
            require_admin("viewer")
        with self.assertRaises(PermissionError):
            require_admin("analyst")
        require_admin("admin")


if __name__ == "__main__":
    unittest.main()
