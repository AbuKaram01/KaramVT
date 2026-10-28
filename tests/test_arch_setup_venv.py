# SPDX-FileCopyrightText: 2026 AbuKaram01
# SPDX-License-Identifier: AGPL-3.0-or-later

"""The script that makes the virtual environment of the packages (and the hook of the Arch one).

It is run against a stand-in python that only records what it is asked.
"""

import os
import subprocess
from pathlib import Path

from packaging_support import PACKAGING, make_executable, needs_bash


def fake_python(directory: Path, log: Path, version: str = "3.13") -> Path:
    """A python3 that answers the version question and 'creates' a venv whose pip only logs its calls."""
    bin_dir = directory / "bin"
    bin_dir.mkdir(exist_ok=True)
    make_executable(bin_dir / "python3", f"""#!/bin/sh
case "$1" in
    -c) echo {version}; exit 0 ;;
    -m) # python3 -m venv --system-site-packages DIR
        DIR="$4"
        echo "python3 -m venv $DIR" >> "{log}"
        mkdir -p "$DIR/bin"
        printf 'home = /usr/bin\\nversion = {version}.1\\n' > "$DIR/pyvenv.cfg"
        cat > "$DIR/bin/pip" <<'PIP'
#!/bin/sh
echo "CMAKE_ARGS=[$CMAKE_ARGS] pip $*" >> "{log}"
echo "$CMAKE_BUILD_PARALLEL_LEVEL" >> "{log}.parallel"
# Installing the app (not updating pip itself): what pip leaves in the folder it builds in (the package's own
# folder), when asked to, and a failure, when asked to.
case "$*" in
    *"/src")
        if [ -n "$FAKE_PIP_LEAVES_BUILD" ]; then
            mkdir -p "$KARAMVT_APP_DIR/src/build/lib" "$KARAMVT_APP_DIR/src/src/karamvt.egg-info"
        fi
        [ -z "$FAKE_PIP_FAILS" ] || exit 1
        # Everything at once fails, installing the program alone (--no-deps) does not.
        case "$*" in *--no-deps*) ;; *) [ -z "$FAKE_PIP_FAILS_AT_ONCE" ] || exit 1 ;; esac ;;
esac
# A library that cannot be installed, when asked to.
[ -z "$FAKE_PIP_FAILS_ON" ] || case "$*" in *"$FAKE_PIP_FAILS_ON"*) exit 1 ;; esac
PIP
        chmod +x "$DIR/bin/pip"
        # What the program says it depends on, for the script that installs the libraries one at a time.
        cat > "$DIR/bin/python3" <<'PYTHON'
#!/bin/sh
printf '%s\\n' 'faster-whisper>=1.1.0,<2.0.0' 'av>=11.0.0,<19.0.0' 'llama-cpp-python' \\
    'PyGObject; sys_platform != "win32"'
PYTHON
        chmod +x "$DIR/bin/python3" ;;
esac
""")
    return bin_dir


def run_setup_process(tmp_path, *arguments, variant=None, version="3.13", extra_env=None, check=True):
    """Run karamvt-setup-venv against the stand-in python; return the finished process, the log and the folder."""
    log = tmp_path / "calls.log"
    log.write_text("")  # Only this run's calls.
    bin_dir = fake_python(tmp_path, log, version)
    app_dir = tmp_path / "opt"
    app_dir.mkdir(exist_ok=True)
    if variant:
        (app_dir / "variant").write_text(variant + "\n")
    env = {**os.environ, "KARAMVT_APP_DIR": str(app_dir), "KARAMVT_PYTHON": str(bin_dir / "python3")}
    env.pop("CMAKE_ARGS", None)
    env.pop("CMAKE_BUILD_PARALLEL_LEVEL", None)
    env.update(extra_env or {})
    done = subprocess.run(["sh", str(PACKAGING / "karamvt-setup-venv"), *arguments], check=check, env=env,
                          capture_output=True, text=True)
    return done, log, app_dir


def run_setup(tmp_path, *arguments, variant=None, version="3.13"):
    """Run karamvt-setup-venv against the stand-in python; return the calls it made and the application folder."""
    _done, log, app_dir = run_setup_process(tmp_path, *arguments, variant=variant, version=version)
    return log.read_text(encoding="utf-8").splitlines(), app_dir


@needs_bash
def test_the_cpu_variant_installs_the_app_without_cuda(tmp_path):
    calls, app_dir = run_setup(tmp_path, variant="cpu")
    assert calls[0] == f"python3 -m venv {app_dir}/venv"
    assert "install --upgrade pip" in calls[1]
    assert calls[2] == f"CMAKE_ARGS=[] pip install --quiet {app_dir}/src" and len(calls) == 3


@needs_bash
def test_the_cuda_variant_builds_llama_cpp_with_cuda(tmp_path):
    calls, app_dir = run_setup(tmp_path, variant="cuda")
    assert calls[-1] == f"CMAKE_ARGS=[-DGGML_CUDA=on] pip install --quiet {app_dir}/src"


@needs_bash
def test_without_a_variant_file_the_cpu_build_is_used(tmp_path):
    calls, app_dir = run_setup(tmp_path)
    assert calls[-1] == f"CMAKE_ARGS=[] pip install --quiet {app_dir}/src"


@needs_bash
def test_an_existing_environment_of_the_same_python_is_reused_not_recreated(tmp_path):
    run_setup(tmp_path, variant="cpu")
    calls, _ = run_setup(tmp_path, variant="cpu")
    assert not any(call.startswith("python3 -m venv") for call in calls)


@needs_bash
def test_an_environment_made_by_another_python_is_recreated(tmp_path):
    run_setup(tmp_path, variant="cpu", version="3.13")
    calls, app_dir = run_setup(tmp_path, variant="cpu", version="3.14")
    assert f"python3 -m venv {app_dir}/venv" in calls
    assert (app_dir / "venv" / "pyvenv.cfg").read_text().count("version = 3.14") == 1


@needs_bash
def test_the_python_hook_does_nothing_without_an_environment_or_when_python_did_not_change(tmp_path):
    calls, _ = run_setup(tmp_path, "--if-python-changed", variant="cpu")
    assert calls == []  # No environment yet: nothing to rebuild.

    run_setup(tmp_path, variant="cpu", version="3.13")
    calls, _ = run_setup(tmp_path, "--if-python-changed", variant="cpu", version="3.13")
    assert calls == []  # Same minor version.


@needs_bash
def test_the_python_hook_rebuilds_the_environment_after_a_new_minor_version(tmp_path):
    run_setup(tmp_path, variant="cuda", version="3.13")
    calls, app_dir = run_setup(tmp_path, "--if-python-changed", variant="cuda", version="3.14")
    assert f"python3 -m venv {app_dir}/venv" in calls
    assert calls[-1] == f"CMAKE_ARGS=[-DGGML_CUDA=on] pip install --quiet {app_dir}/src"


@needs_bash
def test_what_pip_leaves_in_the_package_folder_is_cleared_so_that_the_package_manager_can_remove_the_folder(tmp_path):
    _done, _log, app_dir = run_setup_process(tmp_path, extra_env={"FAKE_PIP_LEAVES_BUILD": "1"})
    assert not (app_dir / "src" / "build").exists()
    assert not list((app_dir / "src").rglob("*.egg-info"))


@needs_bash
def test_a_failed_install_clears_what_pip_left_too_and_fails_the_script(tmp_path):
    done, _log, app_dir = run_setup_process(
        tmp_path, extra_env={"FAKE_PIP_LEAVES_BUILD": "1", "FAKE_PIP_FAILS": "1"}, check=False,
    )
    assert done.returncode != 0
    assert not (app_dir / "src" / "build").exists()


@needs_bash
def test_llama_cpp_is_compiled_on_the_cores_of_the_computer_but_not_on_more_than_four(tmp_path):
    _done, log, _app_dir = run_setup_process(tmp_path)
    level = int(Path(f"{log}.parallel").read_text().split()[-1])
    assert 1 <= level <= 4


@needs_bash
def test_a_choice_of_how_many_cores_to_compile_on_is_kept(tmp_path):
    _done, log, _app_dir = run_setup_process(tmp_path, extra_env={"CMAKE_BUILD_PARALLEL_LEVEL": "7"})
    assert Path(f"{log}.parallel").read_text().split()[-1] == "7"


# --- When everything cannot be installed at once ---

@needs_bash
def test_when_everything_at_once_fails_the_program_and_then_each_library_are_installed_on_their_own(tmp_path):
    done, log, app_dir = run_setup_process(tmp_path, extra_env={"FAKE_PIP_FAILS_AT_ONCE": "1"})
    calls = log.read_text(encoding="utf-8").splitlines()
    assert done.returncode == 0 and "is ready" in done.stdout
    assert calls[2].endswith(f"pip install --quiet {app_dir}/src")                  # all at once, which failed
    assert calls[3].endswith(f"pip install --quiet --no-deps {app_dir}/src")        # then the program alone
    libraries = [call.split("pip install --quiet ", 1)[1] for call in calls[4:]]
    assert libraries == ["faster-whisper>=1.1.0,<2.0.0", "av>=11.0.0,<19.0.0", "llama-cpp-python",
                         'PyGObject; sys_platform != "win32"']


@needs_bash
def test_a_library_that_cannot_be_installed_is_named_and_the_others_are_kept(tmp_path):
    done, log, _app_dir = run_setup_process(
        tmp_path, extra_env={"FAKE_PIP_FAILS_AT_ONCE": "1", "FAKE_PIP_FAILS_ON": "faster-whisper"}, check=False,
    )
    calls = log.read_text(encoding="utf-8")
    assert done.returncode != 0 and "is ready" not in done.stdout
    assert "KaramVT: could not set up faster-whisper>=1.1.0,<2.0.0" in done.stderr
    assert "could not set up av" not in done.stderr and "could not set up llama" not in done.stderr
    assert "llama-cpp-python" in calls and "PyGObject" in calls         # the ones after it were still installed


@needs_bash
def test_when_even_the_program_cannot_be_installed_nothing_else_is_tried(tmp_path):
    done, log, _app_dir = run_setup_process(
        tmp_path, extra_env={"FAKE_PIP_FAILS": "1"}, check=False,
    )
    assert done.returncode != 0 and "the program itself could not be installed" in done.stderr
    assert "faster-whisper" not in log.read_text(encoding="utf-8")


@needs_bash
def test_when_everything_installs_at_once_nothing_is_installed_one_by_one(tmp_path):
    _done, log, _app_dir = run_setup_process(tmp_path)
    assert "--no-deps" not in log.read_text(encoding="utf-8")
