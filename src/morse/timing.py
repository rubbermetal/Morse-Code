"""Morse timing utilities (standard library only)."""


def unit_seconds(wpm) -> float:
    """Return the length of one unit in seconds for the given wpm.

    Uses the PARIS standard: 1.2 / wpm.
    """
    if wpm <= 0:
        raise ValueError("wpm must be greater than 0")
    return 1.2 / wpm


def schedule(morse) -> list:
    """Build a list of (tone, units) tuples for the given morse string.

    tone is True for sound and False for silence.
    """
    if not morse or not morse.strip():
        return []

    allowed = set(".- /")
    for ch in morse:
        if ch not in allowed:
            raise ValueError("not morse: " + morse)

    words = morse.split(" / ")
    result = []

    for i, word in enumerate(words):
        if i > 0:
            result.append((False, 7))
        letters = word.split(" ")
        for j, letter in enumerate(letters):
            if j > 0:
                result.append((False, 3))
            for k, symbol in enumerate(letter):
                if k > 0:
                    result.append((False, 1))
                if symbol == ".":
                    result.append((True, 1))
                else:
                    result.append((True, 3))

    return result


def total_units(sched) -> int:
    """Return the sum of units across all (tone, units) tuples."""
    return sum(units for _, units in sched)
