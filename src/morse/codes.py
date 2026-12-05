MORSE = {
    "A": ".-",
    "B": "-...",
    "C": "-.-.",
    "D": "-..",
    "E": ".",
    "F": "..-.",
    "G": "--.",
    "H": "....",
    "I": "..",
    "J": ".---",
    "K": "-.-",
    "L": ".-..",
    "M": "--",
    "N": "-.",
    "O": "---",
    "P": ".--.",
    "Q": "--.-",
    "R": ".-.",
    "S": "...",
    "T": "-",
    "U": "..-",
    "V": "...-",
    "W": ".--",
    "X": "-..-",
    "Y": "-.--",
    "Z": "--..",
    "0": "-----",
    "1": ".----",
    "2": "..---",
    "3": "...--",
    "4": "....-",
    "5": ".....",
    "6": "-....",
    "7": "--...",
    "8": "---..",
    "9": "----.",
    ".": ".-.-.-",
    ",": "--..--",
    "?": "..--..",
    "'": ".----.",
    "!": "-.-.--",
    "/": "-..-.",
    "(": "-.--.",
    ")": "-.--.-",
    "&": ".-...",
    ":": "---...",
    ";": "-.-.-.",
    "=": "-...-",
    "+": ".-.-.",
    "-": "-....-",
    "_": "..--.-",
    '"': ".-..-.",
    "$": "...-..-",
    "@": ".--.-.",
}


def unsupported(message):
    seen = []
    for char in message:
        if char == " " or char.upper() in MORSE:
            continue
        if char not in seen:
            seen.append(char)
    return seen


def validate(message):
    if not message.strip():
        return False
    return not unsupported(message)


def encode(message):
    unsent = unsupported(message)
    if unsent:
        raise ValueError("cannot send: " + " ".join(unsent))
    words = message.split()
    if not words:
        return ""
    encoded_words = []
    for word in words:
        codes = [MORSE[ch.upper()] for ch in word]
        encoded_words.append(" ".join(codes))
    return " / ".join(encoded_words)
