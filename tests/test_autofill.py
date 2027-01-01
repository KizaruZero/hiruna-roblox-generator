import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock

from autofill import (
    AccountData,
    default_config,
    fill_registration_page,
    generate_test_account,
    load_config,
    save_config,
    validate_config,
)


class AutofillConfigTests(unittest.TestCase):
    def test_default_config_is_valid(self):
        cfg = default_config()
        self.assertEqual(cfg["register_url"], "http://baselab.my.id/register")
        self.assertEqual(validate_config(cfg), cfg)

    def test_invalid_configs(self):
        bad_url = default_config()
        bad_url["register_url"] = "ftp://baselab.my.id/register"
        with self.assertRaises(ValueError):
            validate_config(bad_url)

        bad_timeout = default_config()
        bad_timeout["timeout_ms"] = 100
        with self.assertRaises(ValueError):
            validate_config(bad_timeout)

        bad_selector = default_config()
        bad_selector["selectors"]["username"] = 123
        with self.assertRaises(ValueError):
            validate_config(bad_selector)

    def test_roundtrip_and_missing(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "autofill.json"
            self.assertEqual(load_config(path), default_config())
            cfg = default_config()
            cfg["register_url"] = "http://baselab.my.id/signup"
            cfg["selectors"]["username"] = "#user"
            save_config(cfg, path)
            self.assertEqual(load_config(path), cfg)

    def test_corrupt_config_raises(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "autofill.json"
            path.write_text(json.dumps({"version": 99}), encoding="utf-8")
            with self.assertRaises(ValueError):
                load_config(path)

    def test_generate_test_account(self):
        acct = generate_test_account("female")
        self.assertTrue(acct.username)
        self.assertGreaterEqual(len(acct.password), 12)
        self.assertEqual(acct.gender, "female")
        self.assertTrue(1 <= int(acct.birth_month) <= 12)
        self.assertTrue(1 <= int(acct.birth_day) <= 28)
        self.assertTrue(1990 <= int(acct.birth_year) <= 2004)


class AutofillPageTests(unittest.TestCase):
    def _make_locator(self, tag):
        loc = MagicMock()
        loc.first = loc
        loc.evaluate.return_value = tag
        return loc

    def test_fill_select_and_inputs_with_gender_and_submit(self):
        cfg = default_config()
        acct = AccountData("user123", "Pass!1234", "3", "14", "1999", "male")
        locators = {
            cfg["selectors"]["birthMonth"]: self._make_locator("select"),
            cfg["selectors"]["birthDay"]: self._make_locator("select"),
            cfg["selectors"]["birthYear"]: self._make_locator("select"),
            cfg["selectors"]["username"]: self._make_locator("input"),
            cfg["selectors"]["password"]: self._make_locator("input"),
            cfg["selectors"]["genderMale"]: self._make_locator("button"),
            cfg["selectors"]["submit"]: self._make_locator("button"),
        }
        page = MagicMock()
        page.locator.side_effect = lambda sel: locators[sel]
        logs = []

        fill_registration_page(page, cfg, acct, submit=True, status_cb=logs.append)

        page.goto.assert_called_once()
        locators[cfg["selectors"]["birthMonth"]].select_option.assert_called_once_with(value="3", timeout=cfg["timeout_ms"])
        locators[cfg["selectors"]["username"]].fill.assert_called_once_with("user123", timeout=cfg["timeout_ms"])
        locators[cfg["selectors"]["password"]].fill.assert_called_once_with("Pass!1234", timeout=cfg["timeout_ms"])
        locators[cfg["selectors"]["genderMale"]].click.assert_called_once()
        locators[cfg["selectors"]["submit"]].click.assert_called_once()
        self.assertTrue(any("submit diklik" in line for line in logs))

    def test_fill_without_gender_and_without_submit(self):
        cfg = default_config()
        acct = AccountData("user456", "Pass!5678", "5", "10", "2001", "")
        locators = {
            cfg["selectors"]["birthMonth"]: self._make_locator("input"),
            cfg["selectors"]["birthDay"]: self._make_locator("input"),
            cfg["selectors"]["birthYear"]: self._make_locator("input"),
            cfg["selectors"]["username"]: self._make_locator("input"),
            cfg["selectors"]["password"]: self._make_locator("input"),
        }
        page = MagicMock()
        page.locator.side_effect = lambda sel: locators[sel]

        fill_registration_page(page, cfg, acct, submit=False)

        locators[cfg["selectors"]["birthMonth"]].fill.assert_called_once_with("5", timeout=cfg["timeout_ms"])
        locators[cfg["selectors"]["username"]].fill.assert_called_once_with("user456", timeout=cfg["timeout_ms"])


if __name__ == "__main__":
    unittest.main()

