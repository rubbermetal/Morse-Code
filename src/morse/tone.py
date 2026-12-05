import math
import array
import sys
import wave


def tone_samples(freq, seconds, rate=44100, volume=0.5, ramp=0.005) -> bytes:
    if freq <= 0:
        raise ValueError("freq must be greater than 0")
    if rate <= 0:
        raise ValueError("rate must be greater than 0")
    if volume < 0 or volume > 1:
        raise ValueError("volume must be between 0 and 1")
    if seconds == 0:
        return b""
    n = round(seconds * rate)
    r = round(ramp * rate)
    arr = array.array("h")
    for i in range(n):
        envelope = 1.0
        if r > 0:
            envelope = min(1.0, i / r, (n - 1 - i) / r)
        value = round(volume * 32767 * envelope * math.sin(2 * math.pi * freq * i / rate))
        arr.append(value)
    if sys.byteorder == "big":
        arr.byteswap()
    return arr.tobytes()


def silence_samples(seconds, rate=44100) -> bytes:
    return bytes(2 * round(seconds * rate))


def render(sched, unit, freq, rate=44100, volume=0.5) -> bytes:
    pieces = []
    made = {}   # every dot (and every dash, every gap) is identical: build each once
    for tone, units in sched:
        key = (tone, units)
        if key not in made:
            seconds = units * unit
            if tone:
                made[key] = tone_samples(freq, seconds, rate, volume)
            else:
                made[key] = silence_samples(seconds, rate)
        pieces.append(made[key])
    return b"".join(pieces)


def write_wav(path, pcm, rate=44100) -> None:
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(pcm)
