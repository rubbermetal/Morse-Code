import argparse
import sys
from morse.codes import MORSE, encode, unsupported, validate
from morse.timing import schedule, unit_seconds
from morse.tone import render, write_wav

RATE = 44100


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="morse",
        description="Type a message, hear it as Morse code.",
    )
    parser.add_argument(
        "message",
        nargs="*",
        help="the message to send (asks for one when left out)",
    )
    parser.add_argument(
        "-r",
        "--repeat",
        type=int,
        default=None,
        help="how many times to send it (default 1)",
    )
    parser.add_argument(
        "-w",
        "--wpm",
        type=float,
        default=15.0,
        help="speed in words per minute, 5 to 60 (default 15)",
    )
    parser.add_argument(
        "-f",
        "--freq",
        type=float,
        default=700.0,
        help="tone pitch in Hz, 200 to 2000 (default 700)",
    )
    parser.add_argument(
        "--volume",
        type=float,
        default=0.5,
        help="0 to 1 (default 0.5)",
    )
    parser.add_argument(
        "--wav",
        metavar="FILE",
        default=None,
        help="write the sound to a WAV file instead of playing it",
    )
    return parser


def main(argv=None, player=None, input_fn=input) -> int:
    args = build_parser().parse_args(argv)

    if args.repeat is not None and args.repeat < 1:
        print("morse: --repeat must be at least 1", file=sys.stderr)
        return 2
    if args.wpm < 5 or args.wpm > 60:
        print("morse: --wpm must be between 5 and 60", file=sys.stderr)
        return 2
    if args.freq < 200 or args.freq > 2000:
        print("morse: --freq must be between 200 and 2000", file=sys.stderr)
        return 2
    if args.volume < 0 or args.volume > 1:
        print("morse: --volume must be between 0 and 1", file=sys.stderr)
        return 2

    if args.message:
        text = " ".join(args.message)
        unsent = unsupported(text)
        if unsent:
            print("morse: cannot send: " + " ".join(unsent), file=sys.stderr)
            return 2
        if not validate(text):
            print("morse: the message is empty", file=sys.stderr)
            return 2
        repeat = args.repeat if args.repeat is not None else 1
    else:
        try:
            while True:
                text = input_fn("What message do you want to send? ")
                if validate(text):
                    break
                allowed = " ".join(k for k in MORSE if not k.isalnum())
                print(
                    "Use letters, numbers, spaces and these marks: " + allowed
                )
            if args.repeat is not None:
                repeat = args.repeat
            else:
                while True:
                    answer = input_fn("How many times should I send it? ").strip()
                    if answer.isdigit() and int(answer) >= 1:
                        repeat = int(answer)
                        break
                    print("Please enter a whole number of 1 or more.")
        except (EOFError, KeyboardInterrupt):
            print()
            return 1

    code = encode(text)
    print(code)

    one = schedule(code)
    sched = []
    for n in range(repeat):
        if n > 0:
            sched.append((False, 7))
        sched.extend(one)

    pcm = render(
        sched,
        unit_seconds(args.wpm),
        args.freq,
        rate=RATE,
        volume=args.volume,
    )

    if args.wav is not None:
        try:
            write_wav(args.wav, pcm, RATE)
        except OSError as e:
            print("morse: cannot write " + args.wav + ": " + str(e), file=sys.stderr)
            return 1
        print("wrote " + args.wav)
        return 0
    else:
        if player is None:
            from morse.player import play_pcm

            player = play_pcm
        try:
            player(pcm, RATE)
        except RuntimeError as e:
            print("morse: " + str(e), file=sys.stderr)
            return 1
        except KeyboardInterrupt:
            print()
            return 130
        return 0
