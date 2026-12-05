import array
import math
import sys
import wave

import pytest

from morse.tone import render, silence_samples, tone_samples, write_wav


def samples(pcm):
    arr = array.array("h")
    arr.frombytes(pcm)
    if sys.byteorder == "big":
        arr.byteswap()
    return arr


def test_tone_length_is_exact():
    assert len(tone_samples(700, 0.1, rate=8000)) == 2 * 800
    assert len(tone_samples(700, 0.06, rate=44100)) == 2 * 2646
    assert tone_samples(700, 0, rate=8000) == b""


def test_tone_is_a_sine_at_the_requested_volume():
    s = samples(tone_samples(1000, 0.05, rate=8000, volume=0.5, ramp=0))
    assert max(s) == round(0.5 * 32767)
    assert s[0] == 0
    assert s[2] == round(0.5 * 32767 * math.sin(2 * math.pi * 1000 * 2 / 8000))


def test_tone_fades_in_and_out():
    s = samples(tone_samples(1000, 0.1, rate=8000, volume=1.0, ramp=0.01))
    r = 80
    assert max(abs(v) for v in s[:5]) < 0.1 * 32767
    assert max(abs(v) for v in s[-5:]) < 0.1 * 32767
    assert max(abs(v) for v in s[r:len(s) - r]) > 0.99 * 32767


def test_silence():
    assert silence_samples(0.01, rate=8000) == bytes(160)
    assert silence_samples(0, rate=8000) == b""


@pytest.mark.parametrize("kwargs, msg", [
    ({"freq": 0}, "freq must be greater than 0"),
    ({"rate": 0}, "rate must be greater than 0"),
    ({"volume": 1.5}, "volume must be between 0 and 1"),
    ({"volume": -0.1}, "volume must be between 0 and 1"),
])
def test_tone_rejects_bad_settings(kwargs, msg):
    args = {"freq": 700, "seconds": 0.1, "rate": 8000, "volume": 0.5}
    args.update(kwargs)
    with pytest.raises(ValueError, match=msg):
        tone_samples(**args)


def test_render_lays_out_tone_and_silence_by_units():
    unit, rate = 0.01, 8000                   # 80 samples per unit
    pcm = render([(True, 1), (False, 3), (True, 3)], unit, 700, rate=rate)
    s = samples(pcm)
    assert len(s) == 80 * 7
    assert any(s[:80])                        # dot
    assert not any(s[80:320])                 # 3-unit gap
    assert any(s[320:])                       # dash


def test_render_empty():
    assert render([], 0.1, 700) == b""


def test_write_wav_round_trips(tmp_path):
    pcm = tone_samples(700, 0.02, rate=8000)
    path = tmp_path / "out.wav"
    write_wav(str(path), pcm, rate=8000)
    with wave.open(str(path), "rb") as w:
        assert (w.getnchannels(), w.getsampwidth(), w.getframerate()) == (1, 2, 8000)
        assert w.readframes(w.getnframes()) == pcm


def test_render_matches_building_every_piece_separately():
    sched = [(True, 1), (False, 1), (True, 3), (False, 3), (True, 1), (False, 7), (True, 3)]
    expected = b"".join(
        tone_samples(650, u * 0.03, 8000, 0.4) if t else silence_samples(u * 0.03, 8000) for t, u in sched
    )
    assert render(sched, 0.03, 650, rate=8000, volume=0.4) == expected
