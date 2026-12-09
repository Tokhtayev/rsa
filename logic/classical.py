"""Traceable transformations over the 26-letter Latin teaching alphabet."""

from dataclasses import dataclass
from string import ascii_lowercase, ascii_uppercase


@dataclass(frozen=True)
class LetterStep:
    position: int
    source: str
    result: str
    index: int | None
    offset: int | None
    result_index: int | None
    key_letter: str | None


def letter_index(character: str) -> int | None:
    if character in ascii_uppercase:
        return ord(character) - ord("A")
    if character in ascii_lowercase:
        return ord(character) - ord("a")
    return None


def transform(
    text: str, offsets: tuple[int, ...], *, decrypt: bool = False, keyword: str = ""
) -> tuple[str, list[LetterStep]]:
    steps = []
    letter_count = 0
    for position, character in enumerate(text, 1):
        index = letter_index(character)
        if index is None:
            steps.append(LetterStep(position, character, character, None, None, None, None))
            continue

        key_index = letter_count % len(offsets)
        offset = offsets[key_index] * (-1 if decrypt else 1)
        result_index = (index + offset) % 26
        alphabet = ascii_uppercase if character in ascii_uppercase else ascii_lowercase
        key_letter = keyword[key_index] if keyword else None
        steps.append(
            LetterStep(position, character, alphabet[result_index], index, offset, result_index, key_letter)
        )
        letter_count += 1
    return "".join(step.result for step in steps), steps
