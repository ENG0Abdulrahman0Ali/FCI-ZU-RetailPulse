"""Streamlit smoke checks with synthetic rows and no real database calls."""
from contextlib import ExitStack
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import streamlit as st
from streamlit.testing.v1 import AppTest
import auth
from test_boundaries import sample

APP = str(Path(__file__).resolve().parents[1] / "app.py")


class AppSmokeTests(unittest.TestCase):
    def setUp(self):
        self.stack = ExitStack()
        self.addCleanup(self.stack.close)
        st.cache_data.clear()
        self.addCleanup(st.cache_data.clear)
        self.stack.enter_context(patch("database.get_connection", side_effect=AssertionError("Real SQL forbidden in tests")))
        self.load = self.stack.enter_context(patch("database.load_sales", return_value=sample()))
        self.manual = self.stack.enter_context(patch("database.load_manual_sales", return_value=sample().iloc[:0]))
        self.add = self.stack.enter_context(patch("database.add_sale"))
        self.update = self.stack.enter_context(patch("database.update_sale"))
        self.users = {role: {"role": role, **auth.make_password_record("test-only-password")}
                      for role in auth.ROLES}
        self.stack.enter_context(patch("auth.load_users", return_value=self.users))
        directory = self.stack.enter_context(tempfile.TemporaryDirectory())
        path = Path(directory) / "users.json"
        path.write_text("{}", encoding="utf-8")
        self.stack.enter_context(patch("auth.USERS_PATH", path))

    def app(self, role=None):
        at = AppTest.from_file(APP, default_timeout=30)
        if role:
            at.session_state["account"] = {"username": role, "role": role}
        at.run()
        self.assertFalse(at.exception)
        return at

    def test_login_gate_wrong_password_success_and_logout(self):
        at = self.app()
        self.load.assert_not_called()
        at.text_input[0].set_value("viewer")
        at.text_input[1].set_value("wrong")
        at.button[0].click().run()
        self.assertTrue(at.error)
        self.load.assert_not_called()
        at.text_input[1].set_value("test-only-password")
        at.button[0].click().run()
        self.assertFalse(at.exception)
        self.assertEqual(at.sidebar.radio[0].options, ["Dashboard"])
        at.sidebar.button[0].click().run()
        self.assertFalse(at.exception)
        self.assertEqual(at.text_input[0].label, "Username")

    def test_all_authorized_pages_and_role_restrictions(self):
        for role in auth.ROLES:
            with self.subTest(role=role):
                at = self.app(role)
                self.assertEqual(at.sidebar.radio[0].options, auth.allowed_pages(role))
                for page in auth.allowed_pages(role):
                    at.sidebar.radio[0].set_value(page).run()
                    self.assertFalse(at.exception, page)
                self.add.assert_not_called()
                self.update.assert_not_called()

    def test_deleted_account_loses_access_before_data_load(self):
        del self.users["viewer"]
        at = self.app("viewer")
        self.load.assert_not_called()
        self.assertEqual(at.text_input[0].label, "Username")

    def test_sql_error_does_not_expose_details(self):
        self.load.side_effect = RuntimeError("SECRET_CONNECTION_DETAIL")
        at = self.app("viewer")
        self.assertTrue(at.error)
        self.assertFalse(at.code)
        self.assertNotIn("SECRET_CONNECTION_DETAIL", str(at.error))

    def test_empty_filter_has_zero_kpis(self):
        at = self.app("viewer")
        at.multiselect[0].set_value([]).run()
        self.assertFalse(at.exception)
        self.assertEqual(at.metric[0].value, "£0.00")

    def test_chart_groups_render(self):
        at = self.app("analyst")
        at.sidebar.radio[0].set_value("Visualizations").run()
        for group in at.selectbox[0].options:
            at.selectbox[0].set_value(group).run()
            self.assertFalse(at.exception)

    def test_manual_save_refreshes_cache_and_shows_notice(self):
        at = self.app("admin")
        at.sidebar.radio[0].set_value("Sales Management").run()
        at.button[0].click().run()
        self.assertFalse(at.exception)
        self.add.assert_called_once()
        self.assertEqual(self.add.call_args.kwargs["actor_role"], "admin")
        self.assertTrue(at.success)
        self.assertGreaterEqual(self.load.call_count, 2)

    def test_switching_manual_entry_loads_correct_values(self):
        rows = sample().iloc[:2].copy()
        rows["SaleID"] = [101, 102]
        rows["Description"] = ["First product", "Second product"]
        self.manual.return_value = rows
        at = self.app("admin")
        at.sidebar.radio[0].set_value("Sales Management").run()
        at.selectbox[0].set_value(102).run()
        self.assertFalse(at.exception)
        edit_fields = [field for field in at.text_input if field.label == "Description"]
        self.assertEqual(edit_fields[-1].value, "Second product")
