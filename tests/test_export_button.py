"""Tests for the one EXPORT / CANCEL button (version 3.2).

Gray and disabled without media, green when media is loaded,
red CANCEL while the export runs. The tests use fake objects,
so no window opens.
"""

import unittest

from .helpers import make_app

import FamilySafeCutter as app_module


class FakeButton:

    def __init__(self):
        self.options = {}

    def configure(self, **options):
        self.options.update(options)


class ExportButtonLookTests(unittest.TestCase):

    def look(self, mode):
        return make_app().export_button_look(mode)

    def test_no_media_is_gray_and_disabled(self):
        self.assertEqual(
            self.look("no_media"),
            (app_module.EXPORT_BUTTON_TEXT, "Export.TButton", "disabled")
        )

    def test_ready_is_green_and_enabled(self):
        self.assertEqual(
            self.look("ready"),
            (app_module.EXPORT_BUTTON_TEXT, "Export.TButton", "normal")
        )

    def test_cancel_is_red_and_enabled(self):
        self.assertEqual(
            self.look("cancel"),
            (app_module.CANCEL_BUTTON_TEXT, "Cancel.TButton", "normal")
        )

    def test_cancelling_is_red_and_disabled(self):
        text, style, state = self.look("cancelling")
        self.assertEqual(style, "Cancel.TButton")
        self.assertEqual(state, "disabled")

    def test_unknown_mode_is_disabled(self):
        self.assertEqual(self.look("something")[2], "disabled")


class ExportButtonClickTests(unittest.TestCase):

    def make(self, mode):
        app = make_app()
        app.export_button = FakeButton()
        app.calls = []
        app.start_export = lambda: app.calls.append("export")
        app.cancel_export = lambda: app.calls.append("cancel")
        app.set_export_button(mode)
        return app

    def test_set_export_button_configures_the_button(self):
        app = self.make("cancel")
        self.assertEqual(app.export_button_mode, "cancel")
        self.assertEqual(
            app.export_button.options,
            {
                "text": app_module.CANCEL_BUTTON_TEXT,
                "style": "Cancel.TButton",
                "state": "normal",
            }
        )

    def test_click_in_ready_mode_starts_export(self):
        app = self.make("ready")
        app.export_button_clicked()
        self.assertEqual(app.calls, ["export"])

    def test_click_in_cancel_mode_cancels(self):
        app = self.make("cancel")
        app.export_button_clicked()
        self.assertEqual(app.calls, ["cancel"])

    def test_click_without_media_does_nothing(self):
        for mode in ("no_media", "cancelling"):
            app = self.make(mode)
            app.export_button_clicked()
            self.assertEqual(app.calls, [])


if __name__ == "__main__":
    unittest.main()
