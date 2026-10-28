# SPDX-FileCopyrightText: 2026 AbuKaram01
# SPDX-License-Identifier: AGPL-3.0-or-later

"""The libraries of the two models (faster-whisper, which transcribes, and llama-cpp-python, which translates): are
they installed, and what to tell the user when one is not.

They are large, and a library that is built for the programs' Python by somebody else can be missing for a while on
a distribution whose Python is very new. The program does not need them to start: it needs each one only for the
jobs that use it, and says so when the user starts one of those jobs without it.
"""

from __future__ import annotations

import importlib.util
import sys

TRANSCRIPTION = "transcription"
TRANSLATION = "translation"

# engine -> (the name the library is imported by, the name it is installed by, what needs it)
_LIBRARIES = {
    TRANSCRIPTION: ("faster_whisper", "faster-whisper", "Transcribing speech"),
    TRANSLATION: ("llama_cpp", "llama-cpp-python", "Translating"),
}


class EngineMissingError(RuntimeError):
    """A library that the job needs is not installed. The message says which, and what to do about it."""


def is_installed(module: str) -> bool:
    """Return whether *module* can be imported, without importing it (which for these libraries is slow)."""
    if module in sys.modules:
        return sys.modules[module] is not None   # None is how Python records an import that was forbidden
    try:
        return importlib.util.find_spec(module) is not None
    except (ImportError, ValueError, AttributeError):
        return False


def is_available(engine: str) -> bool:
    """Return whether the library of this engine (``TRANSCRIPTION`` or ``TRANSLATION``) is installed."""
    return is_installed(_LIBRARIES[engine][0])


def missing_message(engine: str) -> str:
    """Return what to tell the user when the library of this engine is not installed."""
    _module, package, job = _LIBRARIES[engine]
    return (
        f"{job} needs the {package} library, which is not installed. On Linux, run "
        "`sudo /usr/lib/karamvt/setup-venv` to set it up; on Windows, reinstall KaramVT."
    )


def problem_with(*engines: str) -> str | None:
    """Return the message about the first of these engines whose library is not installed, or None if all are."""
    for engine in engines:
        if not is_available(engine):
            return missing_message(engine)
    return None


def import_error_to_missing(engine: str, error: ImportError) -> EngineMissingError:
    """Make the error that a job raises when it finds its library missing."""
    return EngineMissingError(missing_message(engine) + f" ({error})")
