# SPDX-FileCopyrightText: 2026 AbuKaram01
# SPDX-License-Identifier: AGPL-3.0-or-later

"""The About dialog, opened through the real application (see gui_support.py)."""

# Fixtures are imported so that pytest finds them by name; used as arguments, they look unused (F401) and
# redefined (F811) to ruff.
# ruff: noqa: F401, F811

from gui_support import Adw, Gtk, downloader, env, pump


def test_the_about_dialog_has_every_field_the_other_programs_fill_in(env):
    app, window = env

    app.activate_action("about", None)
    assert pump(1.0, until=lambda: window.get_visible_dialog() is not None)

    about = window.get_visible_dialog()
    assert isinstance(about, Adw.AboutDialog)
    assert about.get_application_name() == "KaramVT"
    assert about.get_developer_name() == "AbuKaram01"
    assert list(about.get_developers()) == ["AbuKaram01"]
    assert about.get_copyright() == "© 2026 AbuKaram01"
    assert about.get_website() == "https://github.com/AbuKaram01/KaramVT"
    assert about.get_issue_url() == "https://github.com/AbuKaram01/KaramVT/issues"
    assert about.get_license_type() == Gtk.License.AGPL_3_0
    assert about.get_comments()
