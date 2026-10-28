# SPDX-FileCopyrightText: 2026 AbuKaram01
# SPDX-License-Identifier: AGPL-3.0-or-later

"""packaging/build.sh, run with the machine's real dpkg-deb and rpmbuild (each part is skipped without its tool).

Nothing is installed: the packages are only built and then looked into. build.sh also builds the Arch packages when
makepkg is there and the user is not root (that is covered in test_build_arch.py), so on a machine like that these
tests are skipped: they are about the .deb and the .rpm.
"""

import os
import shutil
import subprocess

import pytest

from karamvt import __version__
from packaging_support import ROOT, needs_bash

needs_dpkg = pytest.mark.skipif(shutil.which("dpkg-deb") is None, reason="dpkg-deb is not available")
needs_rpm = pytest.mark.skipif(
    shutil.which("rpmbuild") is None or shutil.which("rpm") is None, reason="rpmbuild and rpm are not available",
)
VARIANTS = [("karamvt", "cpu", "karamvt-cuda"), ("karamvt-cuda", "cuda", "karamvt")]


@pytest.fixture(scope="module")
def dist(tmp_path_factory):
    """The packaging/dist folder of a copy of the project after build.sh ran."""
    arch_would_be_built = shutil.which("makepkg") is not None and hasattr(os, "geteuid") and os.geteuid() != 0
    if arch_would_be_built:
        pytest.skip("makepkg is available, so build.sh would build the Arch packages too (see test_build_arch.py)")
    base = tmp_path_factory.mktemp("build-sh")
    project = base / "project"
    shutil.copytree(
        ROOT, project,
        ignore=shutil.ignore_patterns(".git", ".venv", "__pycache__", ".pytest_cache", ".ruff_cache", "dist", "work",
                                      "*.egg-info"),
    )
    result = subprocess.run(
        ["bash", str(project / "packaging" / "build.sh")], capture_output=True, text=True, cwd=project,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    return project / "packaging" / "dist"


@needs_bash
@needs_dpkg
@pytest.mark.parametrize("name, variant, other", VARIANTS)
def test_the_deb_of_each_variant_is_an_amd64_package_that_conflicts_with_the_other(dist, name, variant, other):
    deb = dist / f"{name}_{__version__}_amd64.deb"
    field = lambda key: subprocess.run(  # noqa: E731
        ["dpkg-deb", "--field", str(deb), key], capture_output=True, text=True, check=True,
    ).stdout.strip()
    assert field("Package") == name and field("Architecture") == "amd64" and field("Conflicts") == other
    for needed in ("python3-venv", "python3-pip", "cmake", "build-essential"):
        assert needed in field("Depends"), needed          # llama-cpp-python is compiled on the user's computer


@needs_bash
@needs_dpkg
@pytest.mark.parametrize("name, variant, other", VARIANTS)
def test_the_deb_carries_the_app_the_launcher_the_setup_script_and_the_variant(dist, name, variant, other, tmp_path):
    subprocess.run(["dpkg-deb", "--raw-extract", str(dist / f"{name}_{__version__}_amd64.deb"), str(tmp_path)],
                   check=True)
    assert (tmp_path / "opt/karamvt/variant").read_text() == variant + "\n"
    assert (tmp_path / "opt/karamvt/src/pyproject.toml").is_file()
    assert (tmp_path / "opt/karamvt/src/src/karamvt/gui/application.py").is_file()
    assert not list(tmp_path.rglob("__pycache__"))
    assert (tmp_path / "usr/bin/karamvt-gui").stat().st_mode & 0o111
    assert (tmp_path / "usr/lib/karamvt/setup-venv").stat().st_mode & 0o111
    entry = (tmp_path / "usr/share/applications/io.github.AbuKaram01.KaramVT.desktop").read_text()
    assert "Exec=karamvt-gui\n" in entry


@needs_bash
@needs_dpkg
def test_the_deb_sets_up_its_environment_without_ever_failing_the_install(dist, tmp_path):
    subprocess.run(["dpkg-deb", "--raw-extract", str(dist / f"karamvt_{__version__}_amd64.deb"), str(tmp_path)],
                   check=True)
    postinst = (tmp_path / "DEBIAN/postinst").read_text()
    assert postinst.startswith("#!/bin/sh\nset -e\n") and "if ! /usr/lib/karamvt/setup-venv; then" in postinst
    assert "pip install" not in postinst                       # one script does that, for all three formats
    assert postinst.rstrip().endswith("exit 0")
    subprocess.run(["sh", "-n", str(tmp_path / "DEBIAN/postinst")], check=True)
    postrm = (tmp_path / "DEBIAN/postrm").read_text()
    assert "rm -rf /opt/karamvt\n" in postrm  # The environment was made at install time, so dpkg never tracked it.
    subprocess.run(["sh", "-n", str(tmp_path / "DEBIAN/postrm")], check=True)


@needs_bash
@needs_rpm
@pytest.mark.parametrize("name, variant, other", VARIANTS)
def test_the_rpm_of_each_variant_is_an_x86_64_package_that_conflicts_with_the_other(
    dist, name, variant, other, tmp_path,
):
    rpm = dist / f"{name}-{__version__}-1.x86_64.rpm"
    query = lambda *arguments: subprocess.run(  # noqa: E731
        ["rpm", "--define", f"_dbpath {tmp_path}", "-qp", *arguments, str(rpm)],
        capture_output=True, text=True, check=True,
    ).stdout
    assert query("--queryformat", "%{NAME} %{ARCH}") == f"{name} x86_64"
    assert other in query("--conflicts")
    files = query("-l")
    for path in ("/usr/lib/karamvt/setup-venv", "/opt/karamvt/variant", "/usr/bin/karamvt-gui"):
        assert path in files, path
    requires = query("--requires")
    # GTK cannot be imported without the typelib of cairo, which is in gobject-introspection: Fedora 44 does not install
    # it with python3-gobject by itself (Fedora 45 does), so the rpm names it.
    for needed in ("python3-gobject", "gobject-introspection", "gtk4", "libadwaita"):
        assert needed in requires, needed
    scripts = query("--scripts")
    assert "if ! /usr/lib/karamvt/setup-venv; then" in scripts and "pip install" not in scripts
    assert "rm -rf /opt/karamvt\n" in scripts
