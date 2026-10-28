# SPDX-FileCopyrightText: 2026 AbuKaram01
# SPDX-License-Identifier: AGPL-3.0-or-later

"""The one-line progress bars of the log: a line that is updated in place while a long loop runs.

A message that starts with ``LIVE_LINE_PREFIX`` is a "live line": a display that keeps a log replaces the previous
live line with it instead of adding a line below, so a long loop shows one line that moves instead of hundreds. Any
other message ends the live line, which stays in the log as it was last shown.
"""

LIVE_LINE_PREFIX = "\r"

# How many characters wide the bar of a live progress line is.
_BAR_WIDTH = 24


def _bar(fraction: float, width: int) -> str:
    filled = int(min(max(fraction, 0.0), 1.0) * width)
    return f"[{'█' * filled}{'░' * (width - filled)}]"


def progress_bar_line(done: int, total: int, width: int = _BAR_WIDTH) -> str:
    """Return a one-line text progress bar such as ``[████████░░░░░░░░]  50%  ·  100/200``.

    Args:
        done: How many items are finished.
        total: How many items there are; zero shows an empty bar.
        width: The number of characters between the brackets.
    """
    fraction = min(max(done / total, 0.0), 1.0) if total > 0 else 0.0
    return f"{_bar(fraction, width)}  {int(fraction * 100):>3d}%  ·  {done}/{total}"


def format_time(seconds: float) -> str:
    """Format a duration in seconds as ``H:MM:SS``."""
    total = int(seconds)
    return f"{total // 3600}:{total % 3600 // 60:02d}:{total % 60:02d}"


def time_bar_line(done: float, total: float, width: int = _BAR_WIDTH) -> str:
    """Return a one-line progress bar of how much of a recording is transcribed: ``[███░░░]  42%  ·  0:12:30/0:29:50``.

    Args:
        done: How many seconds of the recording are done.
        total: The length of the recording in seconds; zero shows an empty bar.
        width: The number of characters between the brackets.
    """
    fraction = min(max(done / total, 0.0), 1.0) if total > 0 else 0.0
    return f"{_bar(fraction, width)}  {int(fraction * 100):>3d}%  ·  {format_time(done)}/{format_time(total)}"
