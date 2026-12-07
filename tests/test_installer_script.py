"""Tests for the Windows setup script (Backlog B-20).

installer/FamilySafeCutter.iss is compiled by Inno Setup in
.github/workflows/build.yml. These tests do not need Inno Setup.
They check the parts that must not change by mistake:
  - the fixed AppId (a new AppId makes a second entry in
    Settings > Apps instead of an upgrade),
  - the version comes from APP_VERSION, not from the script,
  - the setup installs the PyInstaller folder.
"""

import os
import re
import unittest

from . import helpers  # noqa: F401  (adds the repo folder to sys.path)

import FamilySafeCutter as app_module


REPO = os.path.dirname(os.path.abspath(app_module.__file__))
ISS = os.path.join(REPO, "installer", "FamilySafeCutter.iss")
BUILD_YML = os.path.join(REPO, ".github", "workflows", "build.yml")

APP_ID = "{{3D9388A9-F64B-481D-8CB7-A51E4C9FF0B4}"

# The same pattern is used in build.yml to read the version.
VERSION_PATTERN = r'^APP_VERSION = "([0-9.]+)"'


def read(path):
    with open(path, encoding="utf-8") as file:
        return file.read()


class InstallerScriptTests(unittest.TestCase):

    def setUp(self):
        self.iss = read(ISS)

    def test_fixed_app_id(self):
        self.assertIn(f"AppId={APP_ID}", self.iss)

    def test_version_is_given_by_the_build(self):
        self.assertIn("AppVersion={#AppVersion}", self.iss)
        self.assertIn("#ifndef AppVersion", self.iss)
        self.assertNotIn(
            f"AppVersion={app_module.APP_VERSION}", self.iss
        )

    def test_installs_pyinstaller_folder(self):
        self.assertIn(
            'Source: "..\\dist\\FamilySafeCutter\\*"', self.iss
        )
        self.assertIn("recursesubdirs", self.iss)

    def test_program_files_for_all_users(self):
        self.assertIn("DefaultDirName={autopf}", self.iss)
        self.assertIn("PrivilegesRequired=admin", self.iss)

    def test_no_folder_delete_on_uninstall(self):
        # The uninstaller must remove only installed files.
        self.assertNotIn("[UninstallDelete]", self.iss)

    def test_referenced_files_exist(self):
        for name in ("LICENSE", "THIRD-PARTY-NOTICES.txt", "icon.ico"):
            self.assertIn(f"..\\{name}", self.iss)
            self.assertTrue(os.path.isfile(os.path.join(REPO, name)))


class BuildVersionTests(unittest.TestCase):

    def test_build_reads_app_version(self):
        source = read(app_module.__file__)
        match = re.search(VERSION_PATTERN, source, re.MULTILINE)
        self.assertIsNotNone(match)
        self.assertEqual(match.group(1), app_module.APP_VERSION)

    def test_build_yml_uses_same_pattern(self):
        self.assertIn(VERSION_PATTERN, read(BUILD_YML))

    def test_build_yml_makes_setup(self):
        build = read(BUILD_YML)
        self.assertIn("installer\\FamilySafeCutter.iss", build)
        self.assertIn("FamilySafeCutter-Setup-x64", build)


if __name__ == "__main__":
    unittest.main()
