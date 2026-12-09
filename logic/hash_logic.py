"""SHA-256 via hashlib and byte-level avalanche experiments."""

import hashlib
from dataclasses import dataclass


@dataclass(frozen=True)
class AvalancheResult:
    original: bytes
    modified: bytes
    original_digest: str
    modified_digest: str
    changed_bits: tuple[int, ...]

    @property
    def percentage(self) -> float:
        return len(self.changed_bits) / 256 * 100


def calculate_sha256(data: str | bytes) -> str:
    encoded = data.encode("utf-8") if isinstance(data, str) else data
    return hashlib.sha256(encoded).hexdigest()


def get_binary_hash(hex_hash: str) -> str:
    return f"{int(hex_hash, 16):0256b}"


def avalanche(data: bytes, bit_index: int) -> AvalancheResult:
    if not 0 <= bit_index < len(data) * 8:
        raise ValueError("The selected bit is outside the input.")
    byte_index, bit_in_byte = divmod(bit_index, 8)
    modified = bytearray(data)
    modified[byte_index] ^= 1 << (7 - bit_in_byte)
    modified_bytes = bytes(modified)
    original_digest = calculate_sha256(data)
    modified_digest = calculate_sha256(modified_bytes)
    changed = tuple(
        index for index, (original, updated) in enumerate(
            zip(get_binary_hash(original_digest), get_binary_hash(modified_digest))
        ) if original != updated
    )
    return AvalancheResult(data, modified_bytes, original_digest, modified_digest, changed)


def get_avalanche_info(text: str) -> dict[str, str | int | float]:
    """Legacy entry point using the least significant bit of the last input byte."""
    data = text.encode("utf-8") or b"\x00"
    result = avalanche(data, len(data) * 8 - 1)
    return {
        "original": result.original_digest,
        "modified": result.modified_digest,
        "modified_input": result.modified.decode("utf-8", errors="backslashreplace"),
        "diff_bits": len(result.changed_bits),
        "percentage": result.percentage,
    }
