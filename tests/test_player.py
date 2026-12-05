"""play_pcm against a fake pygame, so the tests need no sound card and no pygame install."""
import sys
import types

import pytest

from morse import player


class FakePygame:
    def __init__(self, init_error=None, busy_polls=2):
        self.calls = []
        self.init_error = init_error
        self.busy_polls = busy_polls
        fake = self

        class error(Exception):
            pass

        class Channel:
            def get_busy(self):
                fake.calls.append("get_busy")
                fake.busy_polls -= 1
                return fake.busy_polls >= 0

        class Sound:
            def __init__(self, buffer):
                fake.calls.append(("Sound", len(buffer)))

            def play(self):
                fake.calls.append("play")
                return Channel()

        def init(**kwargs):
            fake.calls.append(("init", kwargs))
            if fake.init_error:
                raise error(fake.init_error)

        def quit():
            fake.calls.append("quit")

        self.module = types.ModuleType("pygame")
        self.module.error = error
        self.module.mixer = types.SimpleNamespace(init=init, Sound=Sound, quit=quit)


@pytest.fixture
def sleeps(monkeypatch):
    log = []
    monkeypatch.setattr(player.time, "sleep", lambda s: log.append(s))
    return log


def use(monkeypatch, fake):
    monkeypatch.setitem(sys.modules, "pygame", fake.module)


def test_plays_and_waits_for_the_whole_sound(monkeypatch, sleeps):
    fake = FakePygame()
    use(monkeypatch, fake)
    player.play_pcm(bytes(8820), rate=44100)
    assert fake.calls[0] == ("init", {"frequency": 44100, "size": -16, "channels": 1, "allowedchanges": 0})
    assert ("Sound", 8820) in fake.calls and "play" in fake.calls
    assert sleeps[0] == pytest.approx(0.1)
    assert fake.calls.count("get_busy") == 3
    assert fake.calls[-1] == "quit"


def test_empty_pcm_does_not_touch_pygame(monkeypatch, sleeps):
    monkeypatch.setitem(sys.modules, "pygame", None)   # importing it would fail
    player.play_pcm(b"")
    assert sleeps == []


def test_missing_pygame_is_a_clear_error(monkeypatch):
    monkeypatch.setitem(sys.modules, "pygame", None)
    with pytest.raises(RuntimeError, match=r"pygame is not installed"):
        player.play_pcm(bytes(4))


def test_no_sound_device_is_a_clear_error(monkeypatch, sleeps):
    fake = FakePygame(init_error="No available audio device")
    use(monkeypatch, fake)
    with pytest.raises(RuntimeError, match="cannot open the sound device: No available audio device"):
        player.play_pcm(bytes(4))


def test_mixer_is_closed_even_when_interrupted(monkeypatch):
    fake = FakePygame()
    use(monkeypatch, fake)

    def interrupt(_):
        raise KeyboardInterrupt

    monkeypatch.setattr(player.time, "sleep", interrupt)
    with pytest.raises(KeyboardInterrupt):
        player.play_pcm(bytes(4))
    assert fake.calls[-1] == "quit"


def test_module_does_not_import_pygame_at_load_time():
    import ast
    import inspect
    tree = ast.parse(inspect.getsource(player))
    top = [n for n in tree.body if isinstance(n, (ast.Import, ast.ImportFrom))]
    assert all("pygame" not in ast.dump(n) for n in top)


def test_pygame_banner_is_hidden(monkeypatch, sleeps):
    monkeypatch.delenv("PYGAME_HIDE_SUPPORT_PROMPT", raising=False)
    use(monkeypatch, FakePygame())
    player.play_pcm(bytes(4))
    assert player.os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] == "1"
