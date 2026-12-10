"""Inspectable SHA-256 compression based on FIPS 180-4.

The app uses hashlib for the canonical digest. This module exposes intermediate
values for teaching and is cross-checked against hashlib in the test suite.
"""

from dataclasses import dataclass
from struct import unpack

MASK = 0xFFFFFFFF
INITIAL = (
    0x6A09E667, 0xBB67AE85, 0x3C6EF372, 0xA54FF53A,
    0x510E527F, 0x9B05688C, 0x1F83D9AB, 0x5BE0CD19,
)
CONSTANTS = (
    0x428A2F98, 0x71374491, 0xB5C0FBCF, 0xE9B5DBA5, 0x3956C25B, 0x59F111F1, 0x923F82A4, 0xAB1C5ED5,
    0xD807AA98, 0x12835B01, 0x243185BE, 0x550C7DC3, 0x72BE5D74, 0x80DEB1FE, 0x9BDC06A7, 0xC19BF174,
    0xE49B69C1, 0xEFBE4786, 0x0FC19DC6, 0x240CA1CC, 0x2DE92C6F, 0x4A7484AA, 0x5CB0A9DC, 0x76F988DA,
    0x983E5152, 0xA831C66D, 0xB00327C8, 0xBF597FC7, 0xC6E00BF3, 0xD5A79147, 0x06CA6351, 0x14292967,
    0x27B70A85, 0x2E1B2138, 0x4D2C6DFC, 0x53380D13, 0x650A7354, 0x766A0ABB, 0x81C2C92E, 0x92722C85,
    0xA2BFE8A1, 0xA81A664B, 0xC24B8B70, 0xC76C51A3, 0xD192E819, 0xD6990624, 0xF40E3585, 0x106AA070,
    0x19A4C116, 0x1E376C08, 0x2748774C, 0x34B0BCB5, 0x391C0CB3, 0x4ED8AA4A, 0x5B9CCA4F, 0x682E6FF3,
    0x748F82EE, 0x78A5636F, 0x84C87814, 0x8CC70208, 0x90BEFFFA, 0xA4506CEB, 0xBEF9A3F7, 0xC67178F2,
)


@dataclass(frozen=True)
class Round:
    word: int
    constant: int
    before: tuple[int, ...]
    after: tuple[int, ...]
    t1: int
    t2: int


@dataclass(frozen=True)
class Block:
    data: bytes
    schedule: tuple[int, ...]
    rounds: tuple[Round, ...]
    output: tuple[int, ...]


@dataclass(frozen=True)
class HashTrace:
    padded: bytes
    blocks: tuple[Block, ...]

    @property
    def digest(self) -> str:
        return "".join(f"{word:08x}" for word in self.blocks[-1].output)


def _rotate(word: int, amount: int) -> int:
    return ((word >> amount) | (word << (32 - amount))) & MASK


def pad(data: bytes) -> bytes:
    zeros = (55 - len(data)) % 64
    return data + b"\x80" + bytes(zeros) + (len(data) * 8).to_bytes(8, "big")


def _schedule(block: bytes) -> tuple[int, ...]:
    words = list(unpack(">16I", block))
    for i in range(16, 64):
        x, y = words[i - 15], words[i - 2]
        s0 = _rotate(x, 7) ^ _rotate(x, 18) ^ (x >> 3)
        s1 = _rotate(y, 17) ^ _rotate(y, 19) ^ (y >> 10)
        words.append((words[i - 16] + s0 + words[i - 7] + s1) & MASK)
    return tuple(words)


def sha256_trace(data: bytes) -> HashTrace:
    padded = pad(data)
    state = INITIAL
    blocks = []
    for offset in range(0, len(padded), 64):
        block = padded[offset:offset + 64]
        schedule = _schedule(block)
        working = state
        rounds = []
        for word, constant in zip(schedule, CONSTANTS):
            a, b, c, d, e, f, g, h = working
            big1 = _rotate(e, 6) ^ _rotate(e, 11) ^ _rotate(e, 25)
            choose = (e & f) ^ (~e & g)
            big0 = _rotate(a, 2) ^ _rotate(a, 13) ^ _rotate(a, 22)
            majority = (a & b) ^ (a & c) ^ (b & c)
            t1 = (h + big1 + choose + constant + word) & MASK
            t2 = (big0 + majority) & MASK
            updated = ((t1 + t2) & MASK, a, b, c, (d + t1) & MASK, e, f, g)
            rounds.append(Round(word, constant, working, updated, t1, t2))
            working = updated
        state = tuple((value + update) & MASK for value, update in zip(state, working))
        blocks.append(Block(block, schedule, tuple(rounds), state))
    return HashTrace(padded, tuple(blocks))
