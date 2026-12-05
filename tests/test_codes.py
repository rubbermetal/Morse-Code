import pytest

from morse.codes import MORSE, encode, unsupported, validate


def test_table_has_letters_digits_and_punctuation():
    assert len(MORSE) == 54
    assert MORSE["A"] == ".-"
    assert MORSE["0"] == "-----"
    assert MORSE["_"] == "..--.-"
    assert MORSE["$"] == "...-..-"
    assert " " not in MORSE


def test_every_code_is_dots_and_dashes_and_unique():
    codes = list(MORSE.values())
    assert all(set(c) <= {".", "-"} and c for c in codes)
    assert len(set(codes)) == len(codes)


def test_unsupported_lists_each_bad_character_once_in_order():
    assert unsupported("Hi #1 #~") == ["#", "~"]
    assert unsupported("ok") == []
    assert unsupported("") == []
    assert unsupported("tab\there") == ["\t"]


def test_validate():
    assert validate("Hello World!")
    assert validate("1234567890")
    assert validate(".,?!'\"/@:;=+&()-_$")
    assert not validate("Invalid#Character")
    assert not validate("Another*Invalid^Char")
    assert not validate("")
    assert not validate("   ")


def test_encode_letters_and_words():
    assert encode("SOS") == "... --- ..."
    assert encode("HELLO") == ".... . .-.. .-.. ---"
    assert encode("1 2 3") == ".---- / ..--- / ...--"
    assert encode("A B C") == ".- / -... / -.-."
    assert encode("Hello, World!") == ".... . .-.. .-.. --- --..-- / .-- --- .-. .-.. -.. -.-.--"


def test_encode_mixed_case_and_numbers():
    assert encode("HeLLo WoRLD") == ".... . .-.. .-.. --- / .-- --- .-. .-.. -.."
    assert encode("456 7890") == "....- ..... -.... / --... ---.. ----. -----"


def test_encode_collapses_spaces():
    assert encode("  Hi   there ") == ".... .. / - .... . .-. ."
    assert encode("") == ""
    assert encode("   ") == ""


def test_encode_rejects_unsupported_characters():
    with pytest.raises(ValueError, match=r"^cannot send: # ~$"):
        encode("a#b~#")


def test_encode_does_not_print(capsys):
    encode("SOS")
    with pytest.raises(ValueError):
        encode("#")
    assert capsys.readouterr().out == ""
