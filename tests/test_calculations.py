import hashlib
import unittest

from logic.caesar_logic import caesar_decrypt, caesar_encrypt, caesar_trace
from logic.hash_logic import avalanche, calculate_sha256
from logic.rsa_logic import apply_key, decrypt, encrypt, extended_gcd, generate_keypair, power_trace
from logic.sha256_trace import pad, sha256_trace
from logic.vigenere_logic import generate_key, vigenere_decrypt, vigenere_encrypt


class ClassicalTest(unittest.TestCase):
    def test_caesar_known_vector(self):
        self.assertEqual(caesar_encrypt("HELLO", 3), "KHOOR")
        self.assertEqual(caesar_decrypt("KHOOR", 3), "HELLO")

    def test_caesar_wraparound_and_case(self):
        self.assertEqual(caesar_encrypt("Zz é Oʻ", 29), "Cc é Rʻ")
        self.assertEqual(caesar_decrypt(caesar_encrypt("aB-z! é", -3), -3), "aB-z! é")

    def test_caesar_trace_matches_calculation(self):
        result, steps = caesar_trace("A!", 1, decrypt=True)
        self.assertEqual(result, "Z!")
        self.assertEqual((steps[0].index, steps[0].offset, steps[0].result_index), (0, -1, 25))
        self.assertIsNone(steps[1].index)

    def test_vigenere_known_vector(self):
        self.assertEqual(vigenere_encrypt("ATTACKATDAWN", "LEMON"), "LXFOPVEFRNHR")
        self.assertEqual(vigenere_decrypt("LXFOPVEFRNHR", "LEMON"), "ATTACKATDAWN")

    def test_vigenere_alignment_and_round_trip(self):
        self.assertEqual(vigenere_encrypt("a", "B"), "b")
        self.assertEqual(vigenere_encrypt("A!a", "ABC"), "A!b")
        self.assertEqual(generate_key("A!a", "abc"), "A B")
        self.assertEqual(vigenere_decrypt(vigenere_encrypt("Hello, Oʻzbek! é", "KEY"), "KEY"), "Hello, Oʻzbek! é")

    def test_vigenere_rejects_invalid_keys(self):
        for key in ("", "LE MON", "123", "é"):
            with self.subTest(key=key), self.assertRaises(ValueError):
                vigenere_encrypt("Hello", key)


class RsaTest(unittest.TestCase):
    def test_textbook_vector(self):
        public, private, phi = generate_keypair(61, 53, 17)
        self.assertEqual((public, private, phi), ((17, 3233), (2753, 3233), 3120))
        self.assertEqual(apply_key(public, 65), 2790)
        self.assertEqual(apply_key(private, 2790), 65)

    def test_utf8_round_trip_and_stable_default(self):
        public, private, phi = generate_keypair(61, 53)
        self.assertEqual(generate_keypair(61, 53), (public, private, phi))
        self.assertEqual(decrypt(private, encrypt(public, "HELLO Oʻzbek 🔑")), "HELLO Oʻzbek 🔑")

    def test_rejects_invalid_primes_exponents_and_values(self):
        for args in ((61, 61), (61, 49), (1009, 53), (61, 53, 1), (61, 53, 12), (2, 3)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                generate_keypair(*args)
        public, _, _ = generate_keypair(3, 5)
        for value in (-1, public[1]):
            with self.subTest(value=value), self.assertRaises(ValueError):
                apply_key(public, value)
        with self.assertRaises(ValueError):
            encrypt(public, "A")

    def test_euclid_and_square_and_multiply_trace(self):
        divisor, x, y = extended_gcd(17, 3120)
        self.assertEqual(divisor, 1)
        self.assertEqual(17 * x + 3120 * y, 1)
        self.assertEqual([step.bit for step in power_trace(65, 17, 3233)], [1, 0, 0, 0, 1])
        self.assertEqual(power_trace(65, 17, 3233)[-1].result, 2790)


class ShaTest(unittest.TestCase):
    def test_known_hashes(self):
        self.assertEqual(calculate_sha256("abc"), "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad")
        self.assertEqual(calculate_sha256(""), "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855")

    def test_padding_at_block_boundary(self):
        self.assertEqual(len(pad(b"x" * 55)), 64)
        self.assertEqual(len(pad(b"x" * 56)), 128)
        self.assertEqual(pad(b"abc")[:4], b"abc\x80")
        self.assertEqual(int.from_bytes(pad(b"abc")[-8:], "big"), 24)

    def test_trace_matches_hashlib_and_known_first_round(self):
        for data in (b"", b"abc", b"x" * 55, b"x" * 56, b"x" * 64, b"x" * 257, "Oʻzbek 🔑".encode()):
            with self.subTest(data=data):
                trace = sha256_trace(data)
                self.assertEqual(trace.digest, hashlib.sha256(data).hexdigest())
                self.assertTrue(all(len(block.rounds) == len(block.schedule) == 64 for block in trace.blocks))
        first = sha256_trace(b"abc").blocks[0].rounds[0]
        self.assertEqual((first.word, first.t1, first.t2, first.after[0]), (0x61626380, 0x54DA50E8, 0x08909AE5, 0x5D6AEBCD))

    def test_avalanche_uses_exactly_one_input_bit(self):
        data = b"abc"
        result = avalanche(data, 23)
        self.assertEqual(result.modified, b"abb")
        self.assertEqual(sum((a ^ b).bit_count() for a, b in zip(result.original, result.modified)), 1)
        digest_distance = (int(result.original_digest, 16) ^ int(result.modified_digest, 16)).bit_count()
        self.assertEqual(len(result.changed_bits), digest_distance)
        self.assertEqual(result.percentage, digest_distance / 256 * 100)

    def test_avalanche_can_produce_non_utf8_bytes(self):
        result = avalanche(b"a", 0)
        self.assertEqual(result.modified, b"\xe1")
        self.assertEqual(result.modified_digest, hashlib.sha256(result.modified).hexdigest())
        for data, index in ((b"", 0), (b"a", 8), (b"a", -1)):
            with self.subTest(data=data, index=index), self.assertRaises(ValueError):
                avalanche(data, index)


if __name__ == "__main__":
    unittest.main()
