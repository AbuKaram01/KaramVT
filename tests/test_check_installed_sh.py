# SPDX-FileCopyrightText: 2026 AbuKaram01
# SPDX-License-Identifier: AGPL-3.0-or-later

"""The script that CI runs inside a container of each distribution to install a package and check it (and the CI job
that runs it) must agree with what the packages really install and with what the program needs."""

import re
import subprocess
from pathlib import Path

import pytest

from packaging_support import needs_bash

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "packaging" / "check-installed.sh"
BUILD = ROOT / "packaging" / "build.sh"
WORKFLOW = ROOT / ".github" / "workflows" / "ci.yml"

# The name a pip package is imported by, where it is not the name of the package.
IMPORT_NAMES = {"faster-whisper": "faster_whisper", "llama-cpp-python": "llama_cpp", "pillow": "PIL"}


@needs_bash
def test_the_script_is_valid_bash():
    done = subprocess.run(["bash", "-n", str(SCRIPT)], capture_output=True, text=True)
    assert done.returncode == 0, done.stderr


@needs_bash
def test_the_script_refuses_to_run_without_a_package_instead_of_touching_the_machine():
    done = subprocess.run(["bash", str(SCRIPT), "deb", "/there/is/no/such.deb"], capture_output=True, text=True)
    assert done.returncode == 2
    assert "no package" in done.stderr
    done = subprocess.run(["bash", str(SCRIPT), "zip", "x"], capture_output=True, text=True)
    assert done.returncode == 2 and "Usage" in done.stderr


def test_every_file_the_script_expects_is_one_the_packages_install():
    script = SCRIPT.read_text(encoding="utf-8")
    build = BUILD.read_text(encoding="utf-8")
    assert (ROOT / "pyproject.toml").is_file() and "/opt/karamvt/src/pyproject.toml" in script
    assert (ROOT / "src/karamvt/gui/window.py").is_file() and "/opt/karamvt/src/src/karamvt/gui/window.py" in script
    for path in ("/usr/bin/karamvt-gui", "/usr/lib/karamvt/setup-venv"):
        assert path in script
        assert f'"$payload{path}"' in build, path                                     # put there by build.sh
    assert "/opt/karamvt/venv/bin/python3" in script


def test_the_script_imports_every_library_that_the_program_depends_on():
    """A dependency added to pyproject.toml has to be checked here too, or nothing looks at it."""
    tomllib = pytest.importorskip("tomllib")  # Python 3.11 and newer; the project still supports 3.10
    project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]
    script = SCRIPT.read_text(encoding="utf-8")
    for requirement in project["dependencies"]:
        name = re.match(r"[A-Za-z0-9_.-]+", requirement).group(0)
        if name == "PyGObject":
            continue                                                                   # checked as "gi" (system)
        module = IMPORT_NAMES.get(name.lower(), name.replace("-", "_"))
        assert module in script, f"{name} is a dependency but {module} is not imported by check-installed.sh"
    assert "import gi" in script and "karamvt.gui.application" in script


def test_the_workflow_runs_the_script_on_a_deb_and_on_an_rpm_distribution():
    text = WORKFLOW.read_text(encoding="utf-8")
    assert "packaging/check-installed.sh" in text
    assert set(re.findall(r"format: (deb|rpm)", text)) == {"deb", "rpm"}
    # What the project claims to support: Ubuntu's LTS, Debian's stable and the Fedora before the newest one.
    for name in ("ubuntu-24.04", "debian-13", "fedora-44"):
        assert re.search(rf"name: {re.escape(name)},.*experimental: false", text), name
    assert re.search(r"name: fedora-latest,.*experimental: false", text)
    # Only the newest Fedora may go without the speech libraries: the program starts without them, but the other
    # distributions have to be able to install them.
    assert re.findall(r"name: (\S+),.*allow_no_speech: 1", text) == ["fedora-latest"]
    assert "KARAMVT_CHECK_ALLOW_NO_SPEECH=${{ matrix.allow_no_speech }}" in text
