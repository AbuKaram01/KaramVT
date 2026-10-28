# SPDX-FileCopyrightText: 2026 AbuKaram01
# SPDX-License-Identifier: AGPL-3.0-or-later

"""While a recording is transcribed the log shows how far it is, as one line that is updated in place: a long video
must never look as if the program had stopped."""

from types import SimpleNamespace

import pytest

from karamvt.core.cancel import CancelToken, OperationCancelled
from karamvt.core.languages import LANGUAGES
from karamvt.core.live_progress import LIVE_LINE_PREFIX, format_time, time_bar_line
from karamvt.core.models import Caption
from karamvt.core.transcription import TranscriptionEngine

ENGLISH = LANGUAGES["en"]


def segments(*spans):
    return [SimpleNamespace(start=start, end=end, text=f"line {index}") for index, (start, end) in enumerate(spans)]


def make_engine(spans, duration=100.0, audio_loader=None):
    """An engine whose model hears ``spans`` in a recording of ``duration`` seconds; returns it and what it says."""
    messages = []
    info = SimpleNamespace(duration=duration) if duration is not None else SimpleNamespace()
    model = SimpleNamespace(transcribe=lambda *args, **kwargs: (iter(segments(*spans)), info))
    engine = TranscriptionEngine("unused", model=model, on_progress=messages.append, audio_loader=audio_loader)
    return engine, messages


def bars(messages):
    return [message[len(LIVE_LINE_PREFIX):].strip() for message in messages if message.startswith(LIVE_LINE_PREFIX)]


def test_the_log_shows_how_far_the_transcription_is_with_each_segment():
    engine, messages = make_engine([(0, 25), (25, 50), (50, 100)], duration=100)
    engine.transcribe("talk.mp4", ENGLISH)
    assert [line.split("]")[1].strip() for line in bars(messages)] == [
        "0%  ·  0:00:00/0:01:40",      # at once, before the first segment: the program has not stopped
        "25%  ·  0:00:25/0:01:40",
        "50%  ·  0:00:50/0:01:40",
        "100%  ·  0:01:40/0:01:40",
        "100%  ·  0:01:40/0:01:40",    # and a last one at the end, whatever silence the recording ended with
    ]


def test_the_last_line_says_one_hundred_percent_even_when_the_speech_stops_early():
    engine, messages = make_engine([(0, 30)], duration=120)
    engine.transcribe("talk.mp4", ENGLISH)
    assert bars(messages)[-1].endswith("100%  ·  0:02:00/0:02:00")


def test_the_lines_are_live_lines_so_the_log_keeps_one_line_that_moves():
    engine, messages = make_engine([(0, 10), (10, 20)], duration=20)
    engine.transcribe("talk.mp4", ENGLISH)
    assert not messages[0].startswith(LIVE_LINE_PREFIX) and "Transcribing" in messages[0]   # a line of its own...
    assert len(messages) > 1 and all(message.startswith(LIVE_LINE_PREFIX) for message in messages[1:])   # ...then one


def test_the_captions_are_what_they_were_with_the_progress_lines_added():
    engine, _ = make_engine([(0, 5), (5, 9)], duration=9)
    assert [(c.start, c.end, c.text) for c in engine.transcribe("talk.mp4", ENGLISH)] == [
        (0, 5, "line 0"), (5, 9, "line 1"),
    ]


@pytest.mark.parametrize("duration", [None, 0, -3, "long"])
def test_a_model_that_does_not_say_how_long_the_recording_is_gets_no_progress_line(duration):
    engine, messages = make_engine([(0, 5), (5, 9)], duration=duration)
    captions = engine.transcribe("talk.mp4", ENGLISH)
    assert len(captions) == 2 and bars(messages) == []


def test_a_resumed_transcription_counts_from_where_the_earlier_run_stopped():
    """The model is given what is left of the audio, so its length is added to the part that was kept."""
    kept = [Caption(0.0, 60.0, "kept")]
    engine, messages = make_engine([(0, 30)], duration=60, audio_loader=lambda path: range(120 * 16000))
    captions = engine.transcribe("talk.mp4", ENGLISH, keep=kept)
    lines = [line.split("]")[1].strip() for line in bars(messages)]
    assert lines[0] == "50%  ·  0:01:00/0:02:00"                  # already half done when it continues
    assert lines[1] == "75%  ·  0:01:30/0:02:00"
    assert [c.text for c in captions] == ["kept", "line 0"] and captions[1].start == 60.0


def test_stopping_in_the_middle_leaves_the_bar_where_it_was():
    token = CancelToken()
    engine, messages = make_engine([(0, 25), (25, 50), (50, 100)], duration=100)
    original = engine._model.transcribe

    def stop_after_the_first(*args, **kwargs):
        generator, info = original(*args, **kwargs)

        def stopping():
            for index, segment in enumerate(generator):
                if index == 1:
                    token.cancel()
                yield segment

        return stopping(), info

    engine._model = SimpleNamespace(transcribe=stop_after_the_first)
    with pytest.raises(OperationCancelled):
        engine.transcribe("talk.mp4", ENGLISH, cancel=token)
    assert bars(messages)[-1].split("]")[1].strip().startswith("25%")   # no hundred percent for what was not done


def test_the_bar_line_of_a_time():
    assert time_bar_line(30, 120) == "[" + "█" * 6 + "░" * 18 + "]   25%  ·  0:00:30/0:02:00"
    assert time_bar_line(0, 0).startswith("[" + "░" * 24 + "]")      # nothing to measure: an empty bar
    assert time_bar_line(500, 100).startswith("[" + "█" * 24 + "]")   # never longer than the bar


@pytest.mark.parametrize("seconds, shown", [(0, "0:00:00"), (59.9, "0:00:59"), (61, "0:01:01"), (3600, "1:00:00"),
                                            (3 * 3600 + 25 * 60 + 7, "3:25:07")])
def test_the_time_is_shown_as_hours_minutes_seconds(seconds, shown):
    assert format_time(seconds) == shown
