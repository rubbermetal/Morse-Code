import ast
import inspect
import wave

import pytest

from morse import cli
from morse.codes import encode
from morse.timing import schedule, total_units, unit_seconds


class Recorder:
    def __init__(self, error=None):
        self.calls = []
        self.error = error

    def __call__(self, pcm, rate):
        self.calls.append((pcm, rate))
        if self.error:
            raise self.error


def answers(*replies):
    replies = list(replies)
    prompts = []

    def ask(prompt):
        prompts.append(prompt)
        if not replies:
            raise EOFError
        return replies.pop(0)

    ask.prompts = prompts
    return ask


def seconds(pcm):
    return len(pcm) / 2 / cli.RATE


def test_message_from_arguments_is_printed_and_played(capsys):
    play = Recorder()
    assert cli.main(["SOS"], player=play) == 0
    assert capsys.readouterr().out == "... --- ...\n"
    (pcm, rate), = play.calls
    assert rate == 44100
    units = total_units(schedule("... --- ..."))
    assert seconds(pcm) == pytest.approx(units * unit_seconds(15), abs=0.01)


def test_words_are_joined(capsys):
    play = Recorder()
    assert cli.main(["hi", "there"], player=play) == 0
    assert capsys.readouterr().out.strip() == encode("hi there")


def test_speed_changes_the_length():
    slow, fast = Recorder(), Recorder()
    cli.main(["-w", "10", "paris"], player=slow)
    cli.main(["--wpm", "20", "paris"], player=fast)
    assert seconds(slow.calls[0][0]) == pytest.approx(2 * seconds(fast.calls[0][0]), rel=0.01)
    assert seconds(fast.calls[0][0]) == pytest.approx(43 * 0.06, abs=0.01)


def test_repeat_adds_a_word_gap_between_copies():
    once, three = Recorder(), Recorder()
    cli.main(["e"], player=once)
    cli.main(["-r", "3", "e"], player=three)
    unit = unit_seconds(15)
    assert seconds(once.calls[0][0]) == pytest.approx(1 * unit, abs=0.002)
    assert seconds(three.calls[0][0]) == pytest.approx((1 + 7 + 1 + 7 + 1) * unit, abs=0.002)


@pytest.mark.parametrize("argv, msg", [
    (["-r", "0", "hi"], "--repeat must be at least 1"),
    (["-w", "4", "hi"], "--wpm must be between 5 and 60"),
    (["-w", "61", "hi"], "--wpm must be between 5 and 60"),
    (["-f", "100", "hi"], "--freq must be between 200 and 2000"),
    (["--volume", "2", "hi"], "--volume must be between 0 and 1"),
    (["a#b", "~"], "cannot send: # ~"),
    (["   "], "the message is empty"),
])
def test_bad_input_is_refused_with_exit_2(argv, msg, capsys):
    play = Recorder()
    assert cli.main(argv, player=play) == 2
    assert capsys.readouterr().err == f"morse: {msg}\n"
    assert play.calls == []


def test_asks_until_the_answers_are_good(capsys):
    play = Recorder()
    ask = answers("bad#", "", "ok", "zero", "0", "2")
    assert cli.main([], player=play, input_fn=ask) == 0
    assert ask.prompts == ["What message do you want to send? "] * 3 + ["How many times should I send it? "] * 3
    out = capsys.readouterr().out
    assert out.count("Use letters, numbers, spaces and these marks: ") == 2
    assert ". , ? ' ! / ( ) & : ; = + - _ \" $ @" in out
    assert out.count("Please enter a whole number of 1 or more.") == 2
    assert out.endswith(encode("ok") + "\n")
    assert len(play.calls) == 1


def test_repeat_option_skips_the_repeat_question():
    ask = answers("ok")
    assert cli.main(["-r", "2"], player=Recorder(), input_fn=ask) == 0
    assert ask.prompts == ["What message do you want to send? "]


def test_ctrl_d_at_a_question_exits_quietly(capsys):
    play = Recorder()
    assert cli.main([], player=play, input_fn=answers()) == 1
    assert play.calls == []
    assert capsys.readouterr().err == ""


def test_wav_option_writes_a_file_instead_of_playing(tmp_path, capsys):
    play = Recorder()
    out = tmp_path / "sos.wav"
    assert cli.main(["--wav", str(out), "sos"], player=play) == 0
    assert play.calls == []
    assert capsys.readouterr().out == f"... --- ...\nwrote {out}\n"
    with wave.open(str(out), "rb") as w:
        assert (w.getnchannels(), w.getsampwidth(), w.getframerate()) == (1, 2, 44100)


def test_unwritable_wav_path_is_an_error(tmp_path, capsys):
    bad = tmp_path / "missing-dir" / "x.wav"
    assert cli.main(["--wav", str(bad), "e"], player=Recorder()) == 1
    assert capsys.readouterr().err.startswith(f"morse: cannot write {bad}: ")


def test_player_error_is_reported(capsys):
    play = Recorder(RuntimeError("cannot open the sound device: none"))
    assert cli.main(["e"], player=play) == 1
    assert capsys.readouterr().err == "morse: cannot open the sound device: none\n"


def test_ctrl_c_while_playing_exits_130():
    assert cli.main(["e"], player=Recorder(KeyboardInterrupt())) == 130


def test_player_module_is_not_imported_at_load_time():
    tree = ast.parse(inspect.getsource(cli))
    top = [n for n in tree.body if isinstance(n, (ast.Import, ast.ImportFrom))]
    assert all("player" not in ast.dump(n) and "pygame" not in ast.dump(n) for n in top)


def test_help_mentions_every_option(capsys):
    with pytest.raises(SystemExit):
        cli.main(["--help"])
    out = capsys.readouterr().out
    for opt in ("--repeat", "--wpm", "--freq", "--volume", "--wav"):
        assert opt in out
