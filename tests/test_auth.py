"""Fail-closed local authentication tests using temporary credential files."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import auth


class AuthenticationTests(unittest.TestCase):
    def test_invalid_roles_have_no_pages(self):
        for role in (None, "", "Admin", "owner"):
            self.assertEqual(auth.allowed_pages(role), [])

    def test_corrupt_or_missing_accounts_fail_closed(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "users.json"
            with patch.object(auth, "USERS_PATH", path):
                self.assertEqual(auth.load_users(), {})
                for text in ("{bad", "[]", "null", "123"):
                    path.write_text(text, encoding="utf-8")
                    self.assertEqual(auth.load_users(), {})
                    self.assertIsNone(auth.authenticate("test", "wrong"))

    def test_valid_wrong_and_unknown_logins(self):
        record = auth.make_password_record("test-only-password")
        users = {"tester": {"role": "viewer", **record},
                 "invalid": {"role": "owner", **record}}
        with patch.object(auth, "load_users", return_value=users):
            self.assertEqual(auth.authenticate(" tester ", "test-only-password"),
                             {"username": "tester", "role": "viewer"})
            for username, password in (("tester", "wrong"), ("absent", "test-only-password"),
                                       ("invalid", "test-only-password")):
                self.assertIsNone(auth.authenticate(username, password))

    def test_malformed_password_records(self):
        for record in ({}, None, {"salt": "zz", "hash": "00", "iterations": 310000},
                       {"salt": "00", "hash": "00", "iterations": 1}):
            self.assertFalse(auth.verify_password("test", record))
