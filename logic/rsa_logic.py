"""Small, deterministic textbook RSA examples for teaching modular arithmetic."""

from dataclasses import dataclass
from math import gcd, isqrt

MIN_PRIME = 2
MAX_PRIME = 997
Key = tuple[int, int]


@dataclass(frozen=True)
class EuclidStep:
    dividend: int
    divisor: int
    quotient: int
    remainder: int


@dataclass(frozen=True)
class PowerStep:
    bit: int
    previous: int
    squared: int
    result: int


def euclid_trace(a: int, b: int) -> list[EuclidStep]:
    steps = []
    while b:
        quotient, remainder = divmod(a, b)
        steps.append(EuclidStep(a, b, quotient, remainder))
        a, b = b, remainder
    return steps


def extended_gcd(a: int, b: int) -> tuple[int, int, int]:
    x, next_x = 1, 0
    y, next_y = 0, 1
    for step in euclid_trace(a, b):
        a, b = b, step.remainder
        x, next_x = next_x, x - step.quotient * next_x
        y, next_y = next_y, y - step.quotient * next_y
    return a, x, y


def mod_inverse(e: int, phi: int) -> int:
    divisor, coefficient, _ = extended_gcd(e, phi)
    if divisor != 1:
        raise ValueError("Modular inverse does not exist.")
    return coefficient % phi


def is_prime(n: int) -> bool:
    return n >= 2 and all(n % divisor for divisor in range(2, isqrt(n) + 1))


def generate_keypair(p: int, q: int, e: int | None = None) -> tuple[Key, Key, int]:
    if not (MIN_PRIME <= p <= MAX_PRIME and MIN_PRIME <= q <= MAX_PRIME):
        raise ValueError("Primes are outside the lesson's range.")
    if p == q or not is_prime(p) or not is_prime(q):
        raise ValueError("Choose two distinct primes.")
    n = p * q
    phi = (p - 1) * (q - 1)
    if e is None:
        e = next((candidate for candidate in range(3, phi, 2) if gcd(candidate, phi) == 1), 0)
    if not 1 < e < phi or gcd(e, phi) != 1:
        raise ValueError("The public exponent must be coprime to φ(n) and between 1 and φ(n).")
    return (e, n), (mod_inverse(e, phi), n), phi


def apply_key(key: Key, value: int) -> int:
    exponent, modulus = key
    if not 0 <= value < modulus:
        raise ValueError("Each input must satisfy 0 ≤ value < n.")
    return pow(value, exponent, modulus)


def power_trace(value: int, exponent: int, modulus: int) -> list[PowerStep]:
    """Left-to-right square-and-multiply using the exponent's binary digits."""
    apply_key((exponent, modulus), value)
    result = 1 % modulus
    steps = []
    for bit in map(int, f"{exponent:b}"):
        previous = result
        squared = result * result % modulus
        result = squared * value % modulus if bit else squared
        steps.append(PowerStep(bit, previous, squared, result))
    return steps


def encrypt(pk: Key, plaintext: str) -> list[int]:
    """Encrypt UTF-8 bytes individually so the lesson can trace each number."""
    return [apply_key(pk, byte) for byte in plaintext.encode("utf-8")]


def decrypt(pk: Key, ciphertext: list[int]) -> str:
    return bytes(apply_key(pk, value) for value in ciphertext).decode("utf-8")
