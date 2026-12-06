"""Shared helpers for the unit tests.

How the tests work without a window
-----------------------------------
FamilySafeCutter builds its window in ``__init__``. The tests do not need
the window. They only need the methods that do the maths.

``FamilySafeCutter.__new__(FamilySafeCutter)`` makes an "empty" object of
the class and does NOT run ``__init__``. So no Tk root and no window open.
Then the test sets only the values that the methods read:
``app.cuts`` and ``app.duration``.

The tests only read and call the app code. They do not change it.
"""

import os
import sys

# Make "import FamilySafeCutter" work from any folder.
REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

from FamilySafeCutter import FamilySafeCutter  # noqa: E402


def make_app(cuts=(), duration=0.0):
    """Return a FamilySafeCutter object without a window.

    cuts:     list of (start, end) pairs in seconds.
    duration: length of the source video in seconds.
    """

    app = FamilySafeCutter.__new__(FamilySafeCutter)
    app.cuts = list(cuts)
    app.duration = float(duration)
    return app
