"""Caesar cipher and per-character modular arithmetic."""

from logic.classical import LetterStep, transform


def caesar_trace(text: str, shift: int, *, decrypt: bool = False) -> tuple[str, list[LetterStep]]:
    return transform(text, (shift % 26,), decrypt=decrypt)


def caesar_encrypt(text: str, shift: int) -> str:
    return caesar_trace(text, shift)[0]


def caesar_decrypt(text: str, shift: int) -> str:
    return caesar_trace(text, shift, decrypt=True)[0]
