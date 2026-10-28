# SPDX-FileCopyrightText: 2026 AbuKaram01
# SPDX-License-Identifier: AGPL-3.0-or-later

"""What is read from a subtitle file is the words of each cue: the markup inside them is gone (the model is never shown
a tag), the entities are decoded, a cue of two lines stays one cue of two lines, and the repeated lines of YouTube's
automatic captions (what yt-dlp downloads) are kept once."""

import pytest

from karamvt.core.subtitle_io import SubtitleFileHandler, clean_cue_text

YOUTUBE_AUTOMATIC = """WEBVTT
Kind: captions
Language: en

00:00:00.160 --> 00:00:02.310 align:start position:0%
 
hello<00:00:00.640><c> world</c><00:00:01.040><c> this</c><00:00:01.280><c> is</c>

00:00:02.310 --> 00:00:02.320 align:start position:0%
hello world this is
 

00:00:02.320 --> 00:00:04.150 align:start position:0%
hello world this is
a<00:00:02.560><c> test</c><00:00:02.960><c> video</c>

00:00:04.150 --> 00:00:04.160 align:start position:0%
a test video
 

00:00:04.160 --> 00:00:06.000 align:start position:0%
a test video
about<00:00:04.480><c> subtitles</c>
"""  # noqa: W291, W293  (the lines of one space are in the files that yt-dlp downloads)


def load(tmp_path, name, content):
    path = tmp_path / name
    path.write_text(content, encoding="utf-8")
    messages = []
    return SubtitleFileHandler().load(str(path), on_progress=messages.append), messages


@pytest.mark.parametrize("typed, words", [
    ("<i>Where are you going</i>", "Where are you going"),
    ("<b>so</b> <u>early</u>?", "so early?"),
    ("<v Anna>Hello</v>", "Hello"),
    ("<c.yellow.bg_blue>Hello</c>", "Hello"),
    ('<font color="#ffff00">Hello</font>', "Hello"),
    ("<lang en>Hello</lang>", "Hello"),
    ("one<br>two", "onetwo"),
    ("hello<00:00:00.640><c> world</c>", "hello world"),
    ("{\\an8}Up at the top", "Up at the top"),
    ("Rock &amp; roll", "Rock & roll"),
    ("a&nbsp;b", "a b"),
    ("1 &lt; 2", "1 < 2"),
    ("&lt;i&gt; is a tag", "<i> is a tag"),                # a tag that was written as text stays text
])
def test_the_markup_of_a_cue_is_removed_and_the_entities_are_decoded(typed, words):
    assert clean_cue_text(typed) == words


@pytest.mark.parametrize("said", [
    "I <3 this",
    "if a<b and c>d then",                                 # not a tag: no such tag name
    "5 < 6 and 7 > 6",
    "email me <at> home",
])
def test_words_that_only_look_like_markup_are_left_alone(said):
    assert clean_cue_text(said) == said


def test_the_lines_of_a_cue_stay_lines_and_the_empty_ones_go():
    assert clean_cue_text("  first   line \n\n <i> </i> \nsecond line") == "first line\nsecond line"


def test_a_cue_of_two_lines_in_an_srt_file_is_one_cue_of_two_lines(tmp_path):
    captions, _ = load(tmp_path, "two.srt", "1\n00:00:01,000 --> 00:00:03,000\nWhere are you going\nso early?\n\n")
    assert [(c.start, c.end, c.text) for c in captions] == [(1.0, 3.0, "Where are you going\nso early?")]


def test_a_cue_of_two_lines_in_a_vtt_file_is_one_cue_of_two_lines(tmp_path):
    captions, _ = load(tmp_path, "two.vtt", "WEBVTT\n\n00:01.000 --> 00:03.000\nWhere are you going\nso early?\n")
    assert [(c.start, c.end, c.text) for c in captions] == [(1.0, 3.0, "Where are you going\nso early?")]


def test_the_tags_of_an_srt_file_are_removed_too(tmp_path):
    content = "1\n00:00:01,000 --> 00:00:03,000\n{\\an8}<i>Hello</i> <font color=\"red\">there</font>\n\n"
    captions, _ = load(tmp_path, "tags.srt", content)
    assert [c.text for c in captions] == ["Hello there"]


def test_a_vtt_file_with_tags_cue_settings_and_speakers_gives_only_the_words(tmp_path):
    content = (
        "WEBVTT\n\n"
        "1\n00:00:01.000 --> 00:00:03.000\n<i>Where are you going</i>\n<b>so early?</b>\n\n"
        "2\n00:00:03.500 --> 00:00:05.000 line:90% align:center\n"
        "<v Anna>Rock &amp; roll &lt;3</v>\nSecond line of the same cue\n"
    )
    captions, _ = load(tmp_path, "tags.vtt", content)
    assert [c.text for c in captions] == [
        "Where are you going\nso early?", "Rock & roll <3\nSecond line of the same cue",
    ]


def test_a_cue_that_held_only_markup_is_left_out_without_being_called_malformed(tmp_path):
    content = "WEBVTT\n\n00:01.000 --> 00:02.000\n<c></c>\n\n00:03.000 --> 00:04.000\nHello\n"
    captions, messages = load(tmp_path, "empty.vtt", content)
    assert [c.text for c in captions] == ["Hello"]
    assert not any("malformed" in message for message in messages)


def test_the_automatic_captions_of_youtube_give_each_line_once(tmp_path):
    captions, messages = load(tmp_path, "auto.en.vtt", YOUTUBE_AUTOMATIC)
    assert [(c.start, c.end, c.text) for c in captions] == [
        (0.16, 2.31, "hello world this is"),
        (2.32, 4.15, "a test video"),
        (4.16, 6.0, "about subtitles"),
    ]
    assert any("5 cues reduced to 3" in message for message in messages)


def test_two_cues_in_a_row_that_say_the_same_in_any_other_file_both_stay(tmp_path):
    content = "WEBVTT\n\n00:01.000 --> 00:02.000\nYes.\n\n00:02.500 --> 00:03.500\nYes.\n"
    captions, messages = load(tmp_path, "yes.vtt", content)
    assert [c.text for c in captions] == ["Yes.", "Yes."]
    assert not any("reduced" in message for message in messages)


def test_a_srt_file_is_never_taken_for_automatic_captions(tmp_path):
    content = "1\n00:00:01,000 --> 00:00:02,000\nYes.\n\n2\n00:00:02,500 --> 00:00:03,500\nYes.\n\n"
    captions, _ = load(tmp_path, "yes.srt", content)
    assert [c.text for c in captions] == ["Yes.", "Yes."]


def test_the_empty_cues_between_the_lines_of_automatic_captions_are_not_called_malformed(tmp_path):
    """yt-dlp's files have a cue with a time and nothing else after most lines: a spacer, not a broken cue."""
    content = (
        "WEBVTT\nKind: captions\nLanguage: en\n\n"
        "00:00:01.160 --> 00:00:03.350 align:start position:0%\n \n[Music]\n\n"
        "00:00:03.350 --> 00:00:03.360 align:start position:0%\n[Music]\n \n\n"
        "00:00:03.360 --> 00:00:07.490 align:start position:0%\n[Music]\nforeign\n\n"
        "00:00:07.490 --> 00:00:07.500 align:start position:0%\n \n \n\n"
        "00:00:07.500 --> 00:00:10.850 align:start position:0%\n \n"
        "a<00:00:08.040><c> central</c><00:00:08.220><c> processing</c><00:00:08.880><c> unit</c>\n"
    )
    captions, messages = load(tmp_path, "spacers.en.vtt", content)
    assert [c.text for c in captions] == ["[Music]", "foreign", "a central processing unit"]
    assert not any("malformed" in message for message in messages)


def test_a_cue_with_a_time_and_no_text_in_any_other_vtt_file_is_still_reported(tmp_path):
    content = "WEBVTT\n\n00:01.000 --> 00:02.000\nHello\n\n00:03.000 --> 00:04.000\n"
    captions, messages = load(tmp_path, "gap.vtt", content)
    assert [c.text for c in captions] == ["Hello"]
    assert messages == ["  Skipped 1 malformed subtitle entry."]
