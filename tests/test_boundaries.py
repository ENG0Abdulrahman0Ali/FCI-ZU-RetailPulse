"""Regression boundaries; all database access is mocked, never real SQL."""
import unittest
from unittest.mock import MagicMock, patch
from datetime import datetime
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import analysis
import charts
import database


def sample():
    return pd.DataFrame([
        ["1", "A", None, 2, "2011-01-01", 3, None, "UK"],
        ["2", "B", "Book", 3, "2011-02-01", 4, "7", "France"],
        ["C3", "A", None, -1, "2011-01-01", 3, None, "UK"],
    ], columns=analysis.DATA_COLUMNS)


class AnalysisBoundaries(unittest.TestCase):
    def test_empty_preparation_has_derived_schema(self):
        frame = analysis.prepare(pd.DataFrame())
        self.assertTrue(frame.empty)
        self.assertTrue({"Cancelled", "TotalSales", "InvoiceYear", "InvoiceMonth"}.issubset(frame.columns))
        self.assertTrue(analysis.scaled_preview(frame).empty)

    def test_invalid_quality_counts_and_finite_sales(self):
        source = sample()
        source["UnitPrice"] = source["UnitPrice"].astype(float)
        source.loc[0, "UnitPrice"] = float("inf")
        source.loc[1, "InvoiceDate"] = "invalid"
        frame = analysis.prepare(source)
        report = analysis.data_quality(frame)
        self.assertEqual(report["Missing or nonfinite prices"], 1)
        self.assertEqual(report["Missing or invalid dates"], 1)
        self.assertTrue(analysis.valid_sales(frame).empty)
        self.assertEqual(len(frame), len(source))

    def test_input_is_unchanged(self):
        source = sample()
        before = source.copy(deep=True)
        analysis.prepare(source)
        pd.testing.assert_frame_equal(source, before)

    def test_empty_aggregates(self):
        frame = analysis.prepare(sample().iloc[:0])
        self.assertEqual(analysis.kpis(frame)["revenue"], 0)
        self.assertEqual(analysis.probability_table(frame), {})
        self.assertTrue(analysis.scaled_preview(frame).empty)
        self.assertEqual(analysis.outlier_summary(frame), {})

    def test_bad_dates_and_null_values_are_excluded(self):
        source = sample()
        source.loc[0, "InvoiceDate"] = "invalid"
        source.loc[1, "Quantity"] = None
        frame = analysis.prepare(source)
        self.assertTrue(analysis.valid_sales(frame).empty)
        self.assertEqual(len(frame), 3)

    def test_constant_scaling_and_zero_probability(self):
        frame = analysis.prepare(sample().iloc[:1])
        self.assertEqual(analysis.scaled_preview(frame)["MinMaxScaled"].iat[0], 0)
        self.assertTrue(pd.isna(analysis.probability_table(frame, "Absent")["P(Cancelled | Absent)"]))


class DatabaseBoundaries(unittest.TestCase):
    def test_invalid_inputs_never_open_connection(self):
        with patch.object(database, "get_connection") as connect:
            for quantity, price, description, country in (
                (1.5, 2, "Pen", "UK"), (float("inf"), 2, "Pen", "UK"),
                (1, float("nan"), "Pen", "UK"), (1, float("inf"), "Pen", "UK"),
                (1, .001, "Pen", "UK"), (1, 1e12, "Pen", "UK"),
                (1, 2, "x" * 256, "UK"), (1, 2, "Pen", "x" * 81),
                (0, 2, "Pen", "UK"), (1, 2, "Pen", " ")
            ):
                with self.subTest(quantity=quantity, price=price):
                    with self.assertRaises(ValueError):
                        database.update_sale(1, description, quantity, price, country, actor_role="admin")
            with self.assertRaises(ValueError):
                database.add_sale("M1", "A", "Pen", 1, datetime(2026, 1, 1), 2, "x" * 31, "UK", actor_role="admin")
            connect.assert_not_called()

    def test_write_functions_reject_non_admin_before_connection(self):
        with patch.object(database, "get_connection") as connect:
            for role in ("viewer", "analyst", "unknown", None):
                with self.subTest(role=role):
                    with self.assertRaises(PermissionError):
                        database.add_sale("M1", "A", "Pen", 1, datetime(2026, 1, 1), 2, "", "UK", actor_role=role)
                    with self.assertRaises(PermissionError):
                        database.update_sale(1, "Pen", 1, 2, "UK", actor_role=role)
            connect.assert_not_called()

    def test_historical_update_rolls_back(self):
        connection = MagicMock()
        connection.cursor.return_value.rowcount = 0
        with patch.object(database, "get_connection", return_value=connection):
            with self.assertRaisesRegex(ValueError, "read-only"):
                database.update_sale(42, "Pen", 1, 2, "UK", actor_role="admin")
        sql, *params = connection.cursor.return_value.execute.call_args.args
        self.assertIn("[Source]=N'manual'", sql)
        self.assertEqual(params[-1], 42)
        connection.rollback.assert_called_once()
        connection.commit.assert_not_called()
        connection.close.assert_called_once()

    def test_manual_insert_is_parameterized_and_committed(self):
        connection = MagicMock()
        with patch.object(database, "get_connection", return_value=connection):
            database.add_sale("M1", "A", "A 'quoted' product", 1, datetime(2026, 1, 1), 2, "", "UK", actor_role="admin")
        sql, *params = connection.cursor.return_value.execute.call_args.args
        self.assertNotIn("quoted", sql)
        self.assertIn("A 'quoted' product", params)
        self.assertIn("N'manual'", sql)
        connection.commit.assert_called_once()
        connection.close.assert_called_once()


class ChartBoundaries(unittest.TestCase):
    def test_constant_heatmap_has_no_undefined_plot(self):
        frame = analysis.prepare(pd.concat([sample().iloc[:1]] * 3, ignore_index=True))
        self.assertIsNone(charts.heatmap_chart(frame))

    def tearDown(self):
        plt.close("all")

    def test_charts_render_small_and_empty_frames(self):
        functions = [charts.line_chart, charts.bar_chart, charts.pie_chart,
                     charts.hist_chart, charts.box_chart, charts.scatter_chart,
                     charts.heatmap_chart, charts.area_chart]
        for rows in (sample(), sample().iloc[:1], sample().iloc[:0]):
            frame = analysis.prepare(rows)
            for function in functions:
                with self.subTest(chart=function.__name__, rows=len(rows)):
                    fig = function(frame)
                    if fig is not None:
                        fig.canvas.draw()
                        plt.close(fig)
                    if frame.empty:
                        self.assertIsNone(fig)
