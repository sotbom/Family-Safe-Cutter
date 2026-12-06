"""Tests for terminate_process (Backlog B-03).

CANCEL must really stop FFmpeg and wait until it has exited, so that
Windows releases the output file and the app can delete it.
These tests do not need FFmpeg.
"""

import subprocess
import sys
import unittest

from .helpers import make_app


class FakeProcess:
    """Records what terminate_process does with the process."""

    def __init__(self, finished=False, kill_error=None):
        self.finished = finished
        self.kill_error = kill_error
        self.calls = []

    def poll(self):
        self.calls.append("poll")
        return 0 if self.finished else None

    def kill(self):
        self.calls.append("kill")
        if self.kill_error:
            raise self.kill_error
        self.finished = True

    def wait(self, timeout=None):
        self.calls.append("wait")
        return 0


class TerminateProcessTests(unittest.TestCase):

    def run_with(self, process):
        app = make_app()
        app.process = process
        app.terminate_process()
        return process

    def test_no_process_does_nothing(self):
        app = make_app()
        app.process = None
        app.terminate_process()  # must not raise

    def test_running_process_is_killed_and_waited_for(self):
        process = self.run_with(FakeProcess())
        self.assertIn("kill", process.calls)
        self.assertIn("wait", process.calls)
        self.assertLess(process.calls.index("kill"),
                        process.calls.index("wait"))

    def test_finished_process_is_not_killed(self):
        process = self.run_with(FakeProcess(finished=True))
        self.assertNotIn("kill", process.calls)

    def test_kill_error_does_not_crash(self):
        # The process can exit at the same moment as the kill.
        process = self.run_with(FakeProcess(kill_error=OSError("gone")))
        self.assertIn("wait", process.calls)

    def test_real_child_process_stops(self):
        child = subprocess.Popen(
            [sys.executable, "-c", "import time; time.sleep(60)"]
        )
        try:
            self.run_with(child)
            self.assertIsNotNone(child.poll())
        finally:
            if child.poll() is None:
                child.kill()
                child.wait()


if __name__ == "__main__":
    unittest.main()
