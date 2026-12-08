# SPDX-FileCopyrightText: 2026 AbuKaram01
# SPDX-License-Identifier: AGPL-3.0-or-later

"""Text that is shown in full: toasts and the choices of a combo row (see gui/widgets.py)."""

# Fixtures are imported so that pytest finds them by name; used as arguments, they look unused (F401) and
# redefined (F811) to ruff.
# ruff: noqa: F401, F811

from gui_support import Adw, Gtk, downloader, env, toast_action, toast_text, walk

from karamvt.gui.widgets import combo_row, make_toast, show_full_choices

LONG = "Whisper model directory not found: /home/karam/.local/share/karamvt/models/faster-whisper-large-v3-turbo"


def test_a_short_message_is_an_ordinary_toast(env):
    toast = make_toast("History cleared", button_label="Undo", timeout=6)
    assert toast.get_title() == "History cleared" and toast.get_custom_title() is None
    assert toast_action(toast) == ("Undo", None) and toast.get_timeout() == 6


def test_a_long_message_wraps_in_full_and_stays_up_longer(env):
    toast = make_toast(LONG)
    label = next(w for w in walk(toast.get_custom_title()) if isinstance(w, Gtk.Label))
    assert toast_text(toast) == LONG and label.get_wrap() and label.get_ellipsize().value_nick == "none"
    assert toast.get_timeout() == 10
    assert make_toast("Subtitle files are translated, not transcribed.", timeout=3).get_timeout() == 3


def test_the_button_of_a_long_message_goes_below_it_and_dismisses_the_toast(env):
    toast = make_toast(LONG, button_label="Download Models", action_name="app.download-models")
    assert toast.get_button_label() is None
    assert toast_action(toast) == ("Download Models", "app.download-models")
    dismissed = []
    toast.dismiss = lambda: dismissed.append(True)  # A toast that is on no overlay cannot be dismissed for real.
    next(w for w in walk(toast.get_custom_title()) if isinstance(w, Gtk.Button)).emit("clicked")
    assert dismissed


def test_every_combo_row_shows_its_choices_in_full(env):
    row = combo_row("Mode", ["Transcribe only (same language)", "Transcribe & Translate"], 0, lambda *_: None)
    assert row.get_list_factory() is not None and row.get_factory() is not None
    plain = Adw.ComboRow(title="Other")
    show_full_choices(plain)
    assert plain.get_list_factory() is not None
