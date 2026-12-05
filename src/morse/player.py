import os
import time


def play_pcm(pcm, rate=44100) -> None:
    if len(pcm) == 0:
        return

    os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")   # no "pygame-ce 2.x" banner on stdout
    try:
        import pygame
    except ImportError:
        raise RuntimeError("pygame is not installed (pip install pygame-ce)") from None

    try:
        pygame.mixer.init(frequency=rate, size=-16, channels=1, allowedchanges=0)
    except pygame.error as e:
        raise RuntimeError("cannot open the sound device: " + str(e)) from None

    try:
        sound = pygame.mixer.Sound(buffer=pcm)
        channel = sound.play()
        time.sleep(len(pcm) / 2 / rate)
        while channel is not None and channel.get_busy():
            time.sleep(0.01)
    finally:
        pygame.mixer.quit()
