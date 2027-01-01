import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from browsers import (Settings, default_settings, load_settings, save_settings,
                      detect_browsers, launch_browser, create_logger, log_event)


class BrowserTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.exe = self.root / "browser.exe"
        self.exe.touch()

    def test_default(self):
        self.assertEqual(default_settings({"Chrome": str(self.exe)}).browser, "Chrome")
        self.assertEqual(default_settings({}).browser, "Windows Default")

    def test_settings_roundtrip(self):
        path = self.root / "settings.json"
        self.assertEqual(load_settings(path, {}).browser, "Windows Default")
        settings = Settings("Custom", str(self.exe))
        save_settings(settings, path)
        self.assertEqual(load_settings(path, {}), settings)

    def test_settings_invalid(self):
        path = self.root / "settings.json"
        path.write_text(json.dumps({"version": 1, "browser": "invalid"}))
        with self.assertRaises(ValueError):
            load_settings(path, {})
        self.assertEqual(json.loads(path.read_text())["browser"], "invalid")

    def test_windows_detection(self):
        chrome = self.root / "Google" / "Chrome" / "Application" / "chrome.exe"
        chrome.parent.mkdir(parents=True)
        chrome.touch()
        with patch("browsers.sys.platform", "win32"), patch.dict("browsers.os.environ", {"LOCALAPPDATA": str(self.root)}, clear=True), patch("browsers.registry_candidates", return_value=[]), patch("browsers.shutil.which", return_value=None):
            self.assertEqual(detect_browsers(), {"Chrome": str(chrome)})

    @patch("browsers.subprocess.Popen")
    def test_named_browser_launch(self, popen):
        launch_browser(Settings("Chrome"), {"Chrome": str(self.exe)}, "registered")
        popen.assert_called_once_with([str(self.exe), "https://www.roblox.com/"], shell=False)

    @patch("browsers.subprocess.Popen")
    def test_custom_browser_launch(self, popen):
        launch_browser(Settings("Custom", str(self.exe)), {}, "relogin")
        popen.assert_called_once_with([str(self.exe), "https://www.roblox.com/login"], shell=False)

    @patch("browsers.webbrowser.open", return_value=True)
    def test_default_browser_launch(self, opening):
        launch_browser(Settings("Windows Default"), {}, "played")
        opening.assert_called_once_with("https://www.roblox.com/discover", new=2)

    @patch("browsers.webbrowser.open", return_value=False)
    def test_default_launch_failure(self, opening):
        with self.assertRaises(RuntimeError):
            launch_browser(Settings("Windows Default"), {}, "registered")
        opening.assert_called_once()

    @patch("browsers.webbrowser.open")
    @patch("browsers.subprocess.Popen")
    def test_missing_no_fallback(self, popen, opening):
        with self.assertRaises(ValueError):
            launch_browser(Settings("Chrome"), {}, "registered")
        popen.assert_not_called()
        opening.assert_not_called()

    @patch("browsers.subprocess.Popen")
    def test_invalid_custom_and_step(self, popen):
        for path in ("relative.exe", str(self.root / "missing.exe"), str(self.root / "command.bat"), str(self.exe) + " --argument"):
            with self.assertRaises(ValueError):
                launch_browser(Settings("Custom", path), {}, "registered")
        with self.assertRaises(ValueError):
            launch_browser(Settings("Custom", str(self.exe)), {}, "https://example.com")
        popen.assert_not_called()

    def test_log_allowlist(self):
        path = self.root / "diagnostics.log"
        logger = create_logger(path)
        self.addCleanup(lambda: [handler.close() for handler in logger.handlers])
        log_event(logger, "Chrome", "launch", "registered", "requested")
        log_event(logger, "Brave", "manual_checkpoint", "registered", "blocked")
        log_event(logger, "some-sensitive-string", "selection", outcome="saved")
        with self.assertRaises(ValueError):
            log_event(logger, "Chrome", "launch", "secret", "requested")
        content = path.read_text()
        self.assertIn("selected_browser=Chrome", content)
        self.assertIn("outcome=blocked", content)
        self.assertIn("selected_browser=unknown", content)
        self.assertNotIn("some-sensitive-string", content)
        self.assertNotIn("secret", content)


if __name__ == "__main__":
    unittest.main()
