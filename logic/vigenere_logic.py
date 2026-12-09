"""Vigenère over A–Z, preserving case and skipping other characters."""

from string import ascii_letters

from logic.classical import LetterStep, transform


def _normalize_key(key: str) -> str:
    if not key or any(letter not in ascii_letters for letter in key):
        raise ValueError("The keyword must contain only letters A–Z.")
    return key.upper()


def generate_key(string: str, key: str) -> str:
    """Return the repeated key aligned with the input, using spaces at skipped positions."""
    return "".join(step.key_letter or " " for step in vigenere_trace(string, key)[1])


def vigenere_trace(text: str, key: str, *, decrypt: bool = False) -> tuple[str, list[LetterStep]]:
    keyword = _normalize_key(key)
    offsets = tuple(ord(letter) - ord("A") for letter in keyword)
    return transform(text, offsets, decrypt=decrypt, keyword=keyword)


def vigenere_encrypt(string: str, key: str) -> str:
    return vigenere_trace(string, key)[0]


def vigenere_decrypt(cipher_text: str, key: str) -> str:
    return vigenere_trace(cipher_text, key, decrypt=True)[0]
