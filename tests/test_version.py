"""Tests for the version value (Backlog B-21).

The window title and the header label must show the same version.
Both use APP_VERSION.
"""

import unittest

from . import helpers  # noqa: F401  (adds the repo folder to sys.path)

import FamilySafeCutter as app_module


class VersionTests(unittest.TestCase):

    def test_title_uses_app_version(self):
        self.assertTrue(
            app_module.APP_TITLE.endswith(f"V{app_module.APP_VERSION}")
        )

    def test_no_hard_coded_version_in_header_label(self):
        # The old header label had " // V4.0" as fixed text.
        with open(app_module.__file__, encoding="utf-8") as file:
            source = file.read()
        self.assertNotIn('" // V4.0"', source)
        self.assertIn('f" // V{APP_VERSION}"', source)


if __name__ == "__main__":
    unittest.main()
