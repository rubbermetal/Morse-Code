# txt-morse

Type a message and hear it as International Morse code, with correct timing:
a dash is three dots long, and the gaps are 1 unit inside a letter, 3 between
letters and 7 between words. Speed is set in words per minute (the PARIS
standard), and the tone is generated in code, so there are no sound files.

## Install

Needs Python 3.9 or newer. pygame-ce (the maintained fork of pygame, still `import pygame`) is used for playback and is installed
automatically.

```bash
git clone https://github.com/rubbermetal/Morse-Code.git
cd Morse-Code
python3 -m venv venv
venv/bin/pip install .
```

This gives you the `morse` command in `venv/bin/`. Without installing, run it
from the checkout with `PYTHONPATH=src python3 -m morse`.

## Usage

```text
morse [-h] [-r REPEAT] [-w WPM] [-f FREQ] [--volume VOLUME] [--wav FILE] [message ...]
```

| Option | Meaning | Default |
|--------|---------|---------|
| `message` | the text to send; asks for it when left out | |
| `-r`, `--repeat` | how many times to send it | 1 (asks in interactive mode) |
| `-w`, `--wpm` | speed in words per minute, 5 to 60 | 15 |
| `-f`, `--freq` | tone pitch in Hz, 200 to 2000 | 700 |
| `--volume` | 0 to 1 | 0.5 |
| `--wav FILE` | write a WAV file instead of playing | |

Examples:

```bash
morse SOS                          # prints "... --- ..." and plays it
morse -w 20 -r 3 "CQ CQ DE N0CALL" # faster, sent three times
morse -f 550 --volume 0.3 hello    # lower and quieter
morse --wav sos.wav SOS            # save to a file, no sound card needed
morse                              # asks for the message and the repeat count
```

Allowed characters: letters, digits, spaces and `. , ? ' ! / ( ) & : ; = + - _ " $ @`.
Anything else is refused with a message listing the characters that cannot be sent.

Exit status: 0 on success, 1 if the sound device or the WAV file fails,
2 for bad options or a message that cannot be sent, 130 if stopped with Ctrl+C.

## Tests

```bash
venv/bin/pip install pytest
venv/bin/python -m pytest
```

The tests need no sound card and no pygame: playback is tested against a fake.

## Layout

| File | Job |
|------|-----|
| `src/morse/codes.py` | the Morse table, input checking, text to dots and dashes |
| `src/morse/timing.py` | dots and dashes to a schedule of tone and silence in units |
| `src/morse/tone.py` | the schedule to 16-bit audio, plus WAV writing |
| `src/morse/player.py` | plays the audio through pygame |
| `src/morse/cli.py` | the `morse` command |

## License

GNU General Public License v3 or later — see [LICENSE](LICENSE).
