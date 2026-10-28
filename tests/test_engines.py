# SPDX-FileCopyrightText: 2026 AbuKaram01
# SPDX-License-Identifier: AGPL-3.0-or-later

"""The program starts, and the jobs that do not need a model library run, when that library is not installed."""

import subprocess
import sys
from pathlib import Path

import pytest

from karamvt.core import engines
from karamvt.core.llm_loader import load_llm
from karamvt.core.transcription import load_whisper_model

SOURCES = Path(__file__).resolve().parent.parent / "src"
# The real function: conftest replaces it in every test with one that says that everything is installed.
REAL_IS_INSTALLED = engines.is_installed


@pytest.fixture
def real_check(monkeypatch):
    monkeypatch.setattr(engines, "is_installed", REAL_IS_INSTALLED)


def test_a_library_that_is_not_there_is_not_installed(real_check):
    assert engines.is_installed("os") is True
    assert engines.is_installed("no_such_library_anywhere") is False


def test_a_library_whose_import_was_forbidden_is_not_installed(real_check, monkeypatch):
    monkeypatch.setitem(sys.modules, "faster_whisper", None)       # how Python records a forbidden import
    assert engines.is_installed("faster_whisper") is False


def test_a_stand_in_in_sys_modules_counts_as_installed(real_check, monkeypatch):
    monkeypatch.setitem(sys.modules, "llama_cpp", object())
    assert engines.is_installed("llama_cpp") is True


def test_the_message_names_the_library_and_says_how_to_set_it_up(monkeypatch):
    monkeypatch.setattr(engines, "is_installed", lambda module: False)
    transcription = engines.problem_with(engines.TRANSCRIPTION)
    translation = engines.problem_with(engines.TRANSLATION)
    assert "faster-whisper" in transcription and "llama-cpp-python" in translation
    assert all("sudo /usr/lib/karamvt/setup-venv" in text and "reinstall KaramVT" in text
               for text in (transcription, translation))


def test_nothing_to_say_when_everything_is_installed_or_nothing_is_needed(monkeypatch):
    assert engines.problem_with(engines.TRANSCRIPTION, engines.TRANSLATION) is None   # conftest: all installed
    monkeypatch.setattr(engines, "is_installed", lambda module: False)
    assert engines.problem_with() is None


def test_the_first_missing_library_is_the_one_that_is_reported(monkeypatch):
    monkeypatch.setattr(engines, "is_installed", lambda module: module != "llama_cpp")
    assert "faster-whisper" not in engines.problem_with(engines.TRANSCRIPTION, engines.TRANSLATION)
    assert "llama-cpp-python" in engines.problem_with(engines.TRANSCRIPTION, engines.TRANSLATION)


def test_loading_the_translation_model_without_its_library_raises_the_error_that_says_so(monkeypatch):
    monkeypatch.setitem(sys.modules, "llama_cpp", None)
    with pytest.raises(engines.EngineMissingError, match="llama-cpp-python"):
        load_llm("model.gguf", 2048, on_progress=lambda _message: None)


def test_loading_the_speech_model_without_its_library_raises_the_error_that_says_so(monkeypatch):
    monkeypatch.setitem(sys.modules, "faster_whisper", None)
    with pytest.raises(engines.EngineMissingError, match="faster-whisper"):
        load_whisper_model("model-folder", on_progress=lambda _message: None)


def test_the_modules_of_the_program_import_without_the_model_libraries():
    """The point of all of it: a program whose libraries cannot be installed still opens."""
    pytest.importorskip("gi")
    program = (
        "import sys\n"
        "sys.modules['faster_whisper'] = None\n"
        "sys.modules['faster_whisper.audio'] = None\n"
        "sys.modules['llama_cpp'] = None\n"
        f"sys.path.insert(0, {str(SOURCES)!r})\n"
        "import gi\n"
        "gi.require_version('Gtk', '4.0'); gi.require_version('Adw', '1')\n"
        "import karamvt.core.pipelines, karamvt.core.translation, karamvt.core.text_translation\n"
        "import karamvt.gui.application, karamvt.gui.window\n"
        "print('imported')\n"
    )
    done = subprocess.run([sys.executable, "-c", program], capture_output=True, text=True)
    assert done.returncode == 0 and "imported" in done.stdout, done.stderr
