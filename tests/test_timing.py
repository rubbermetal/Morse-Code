import pytest

from morse.codes import encode
from morse.timing import schedule, total_units, unit_seconds

T, F = True, False


def test_unit_seconds_follows_paris_standard():
    assert unit_seconds(12) == pytest.approx(0.1)
    assert unit_seconds(20) == pytest.approx(0.06)
    assert unit_seconds(5) == pytest.approx(0.24)


@pytest.mark.parametrize("bad", [0, -3])
def test_unit_seconds_rejects_non_positive(bad):
    with pytest.raises(ValueError, match="wpm must be greater than 0"):
        unit_seconds(bad)


def test_symbols_inside_a_letter_are_one_unit_apart():
    assert schedule("..") == [(T, 1), (F, 1), (T, 1)]
    assert schedule(".-") == [(T, 1), (F, 1), (T, 3)]


def test_letters_are_three_units_apart():
    assert schedule(". -") == [(T, 1), (F, 3), (T, 3)]


def test_words_are_seven_units_apart():
    assert schedule(". / -") == [(T, 1), (F, 7), (T, 3)]


def test_sos():
    assert schedule("... --- ...") == [
        (T, 1), (F, 1), (T, 1), (F, 1), (T, 1), (F, 3),
        (T, 3), (F, 1), (T, 3), (F, 1), (T, 3), (F, 3),
        (T, 1), (F, 1), (T, 1), (F, 1), (T, 1),
    ]


def test_no_silence_at_either_end():
    sched = schedule(encode("hi there"))
    assert sched[0][0] is True and sched[-1][0] is True


def test_tone_and_silence_alternate():
    sched = schedule(encode("Hello, World!"))
    assert all(a[0] != b[0] for a, b in zip(sched, sched[1:]))


def test_paris_is_fifty_units_with_its_word_gap():
    # The PARIS standard: "PARIS " is 50 units, so PARIS alone is 43 and the word gap adds 7.
    assert total_units(schedule(encode("PARIS"))) == 43
    assert total_units(schedule(encode("PARIS PARIS"))) == 43 + 7 + 43


def test_empty():
    assert schedule("") == []
    assert schedule("   ") == []
    assert total_units([]) == 0


def test_rejects_text_that_is_not_morse():
    with pytest.raises(ValueError, match="not morse"):
        schedule(".- x")


def test_types():
    for tone, units in schedule(encode("ok")):
        assert type(tone) is bool and type(units) is int
