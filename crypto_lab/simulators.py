"""Interactive simulators and visualizations backed by pure calculations."""

from dataclasses import dataclass
from html import escape
from math import gcd
from string import ascii_uppercase

import streamlit as st

from crypto_lab.ui import t, table
from logic.caesar_logic import caesar_trace
from logic.classical import LetterStep
from logic.hash_logic import AvalancheResult, avalanche, calculate_sha256, get_binary_hash
from logic.rsa_logic import (
    MAX_PRIME, MIN_PRIME, Key, apply_key, decrypt, encrypt, euclid_trace, extended_gcd,
    generate_keypair, is_prime, power_trace,
)
from logic.sha256_trace import sha256_trace
from logic.vigenere_logic import vigenere_trace


def result_block(label: str, value: str) -> None:
    if value:
        st.markdown(f"**{label}**")
        st.code(value, language=None, wrap_lines=True)
    else:
        st.caption(t("The result is empty.", "Natija bo‘sh."))


def prompt_for_trace() -> None:
    st.info(t("Enter a valid input in the simulator to see the trace.",
              "Hisobni ko‘rish uchun simulyatorga to‘g‘ri qiymat kiriting."))


def load_example(values: dict[str, object]) -> None:
    st.session_state.update(values)


def operation(key: str) -> str:
    labels = {"encrypt": t("Encrypt", "Shifrlash"), "decrypt": t("Decrypt", "Deshifrlash")}
    return st.radio(t("Operation", "Amal"), labels, horizontal=True, key=key,
                    format_func=labels.__getitem__)


@dataclass(frozen=True)
class ClassicalState:
    steps: list[LetterStep]
    offset: int | None


def classical_simulator(vigenere: bool = False) -> ClassicalState | None:
    prefix = "vigenere" if vigenere else "caesar"
    default = "ATTACK AT DAWN" if vigenere else "HELLO"
    st.header(t("Transform a message", "Xabarni o‘zgartiring"))
    st.button(t("Load worked example", "Yechilgan misolni yuklash"), key=f"{prefix}_example",
              on_click=load_example, args=({
                  f"{prefix}_text": default,
                  f"{prefix}_key": "LEMON" if vigenere else 3,
                  f"{prefix}_mode": "encrypt",
              },))
    controls, output = st.columns([3, 2], gap="large")
    with controls:
        mode = operation(f"{prefix}_mode")
        decrypting = mode == "decrypt"
        label = t("Ciphertext", "Shifrmatn") if decrypting else t("Plaintext", "Ochiq matn")
        text = st.text_area(label, value=default, max_chars=120, key=f"{prefix}_text")
        if vigenere:
            key = st.text_input(t("Keyword (A–Z)", "Kalit so‘z (A–Z)"), value="LEMON",
                                max_chars=26, key=f"{prefix}_key")
            try:
                result, steps = vigenere_trace(text, key, decrypt=decrypting)
            except ValueError:
                st.error(t("Enter a keyword containing only A–Z letters.",
                           "Faqat A–Z harflaridan iborat kalit so‘z kiriting."))
                return None
            offset = None
        else:
            shift = st.slider(t("Shift", "Siljish"), 0, 25, 3, key=f"{prefix}_key")
            result, steps = caesar_trace(text, shift, decrypt=decrypting)
            offset = -shift if decrypting else shift
        st.caption(t("Other characters remain unchanged.", "Boshqa belgilar o‘zgarishsiz qoladi."))
    with output:
        with st.container(border=True):
            st.subheader(t("Result", "Natija"))
            result_block(t("Plaintext", "Ochiq matn") if decrypting else t("Ciphertext", "Shifrmatn"), result)
            st.caption(t("See Visual trace for the arithmetic behind each letter.",
                         "Har bir harf hisobi uchun Ko‘rgazmali hisob bo‘limini oching."))
    return ClassicalState(steps, offset)


def classical_visual(state: ClassicalState | None) -> None:
    st.header(t("Trace the letter shifts", "Harflar siljishini kuzating"))
    if state is None:
        prompt_for_trace()
        return
    if state.offset is not None:
        st.subheader(t("Alphabet alignment", "Alifbolarni moslash"))
        rotated = [ascii_uppercase[(index + state.offset) % 26] for index in range(26)]
        table(
            [t("Index", "Indeks"), *map(str, range(26))],
            [(t("Input", "Kirish"), *ascii_uppercase), (t("Output", "Chiqish"), *rotated)],
            t("Alphabet alignment", "Alifbolarni moslash"),
        )
    if not state.steps:
        prompt_for_trace()
        return
    positions = [step.position for step in state.steps]
    selected = st.select_slider(
        t("Inspect a character position", "Belgi o‘rnini tanlang"), positions,
        format_func=lambda position: f"{position} · {state.steps[position - 1].source!r}",
        key="letter_position",
    )
    step = state.steps[selected - 1]
    if step.index is not None:
        st.latex(f"({step.index}{step.offset:+}) \\bmod 26 = {step.result_index}")
    else:
        st.caption(t("This character is outside A–Z and stays unchanged.",
                     "Bu belgi A–Z alifbosiga kirmaydi va o‘zgarmaydi."))
    headers = [
        t("Position", "O‘rin"), t("Input", "Kirish"), t("Index", "Indeks"),
        t("Key letter", "Kalit harfi"), t("Shift", "Siljish"),
        t("Remainder", "Qoldiq"), t("Output", "Chiqish"),
    ]
    rows = [
        (
            row.position, row.source if not row.source.isspace() else repr(row.source),
            "—" if row.index is None else row.index, row.key_letter or "—",
            "—" if row.offset is None else f"{row.offset:+}",
            "—" if row.result_index is None else row.result_index,
            row.result if not row.result.isspace() else repr(row.result),
        )
        for row in state.steps
    ]
    table(headers, rows, t("Character calculations", "Belgilar hisobi"))


@dataclass(frozen=True)
class RsaState:
    p: int
    q: int
    public: Key
    private: Key
    phi: int
    key: Key
    values: list[int]


def _rsa_values(mode: str, form: str, modulus: int) -> list[int] | None:
    if form == "number":
        raw = st.number_input(t("Input integer", "Kirish soni"), value=2790 if mode == "decrypt" else 65,
                              min_value=0, max_value=1_000_000, key=f"rsa_integer_{mode}")
        values = [raw]
    elif mode == "encrypt":
        raw = st.text_area(t("Plaintext (UTF-8)", "Ochiq matn (UTF-8)"), "HELLO",
                           max_chars=64, key="rsa_plaintext")
        values = list(raw.encode("utf-8"))
    else:
        raw = st.text_area(t("Ciphertext integers", "Shifrmatn sonlari"), "2790",
                           max_chars=512, key="rsa_ciphertext",
                           help=t("Separate integers with commas or spaces.", "Sonlarni vergul yoki bo‘sh joy bilan ajrating."))
        tokens = raw.replace(",", " ").split()
        if any(not token.isascii() or not token.isdecimal() or len(token) > 7 for token in tokens):
            st.error(t("Use only nonnegative decimal integers separated by commas or spaces.",
                       "Faqat vergul yoki bo‘sh joy bilan ajratilgan manfiy bo‘lmagan o‘nlik sonlarni kiriting."))
            return None
        values = [int(token) for token in tokens]
    if any(value >= modulus for value in values):
        st.error(t(f"Every input value must be between 0 and {modulus - 1}. Choose larger primes for bytes outside that range.",
                   f"Har bir kirish qiymati 0 va {modulus - 1} oralig‘ida bo‘lishi kerak. Oraliqdan tashqari baytlar uchun kattaroq tub sonlarni tanlang."))
        return None
    return values


def rsa_simulator() -> RsaState | None:
    st.header(t("Build a key pair", "Kalit juftligini hosil qiling"))
    st.button(t("Load worked example", "Yechilgan misolni yuklash"), key="rsa_example",
              on_click=load_example, args=({
                  "rsa_p": 61, "rsa_q": 53, "rsa_e": 17,
                  "rsa_form": "number", "rsa_mode": "encrypt", "rsa_integer_encrypt": 65,
              },))
    p_col, q_col, e_col = st.columns(3)
    p = p_col.number_input(t("Prime p", "Tub son p"), MIN_PRIME, MAX_PRIME, 61, key="rsa_p")
    q = q_col.number_input(t("Prime q", "Tub son q"), MIN_PRIME, MAX_PRIME, 53, key="rsa_q")
    e = e_col.number_input(t("Public exponent e", "Ochiq daraja ko‘rsatkichi e"),
                           2, MAX_PRIME ** 2, 17, key="rsa_e")
    if p == q or not is_prime(p) or not is_prime(q):
        st.error(t("Choose two distinct primes.", "Ikki har xil tub sonni tanlang."))
        return None
    phi = (p - 1) * (q - 1)
    if not 1 < e < phi or gcd(e, phi) != 1:
        st.error(t(f"Choose e with 1 < e < {phi} and gcd(e, {phi}) = 1.",
                   f"1 < e < {phi} va EKUB(e, {phi}) = 1 shartlarini bajaradigan e ni tanlang."))
        return None
    public, private, phi = generate_keypair(p, q, e)
    k1, k2, k3 = st.columns(3)
    k1.metric(t("Modulus n", "Modul n"), public[1])
    k2.metric(t("Totient φ(n)", "Eyler funksiyasi φ(n)"), phi)
    k3.metric(t("Private exponent d", "Yopiq daraja ko‘rsatkichi d"), private[0])
    controls, output = st.columns([3, 2], gap="large")
    with controls:
        mode = operation("rsa_mode")
        forms = {
            "number": t("Integer", "Butun son"),
            "text": t("Text / byte list", "Matn / baytlar ro‘yxati"),
        }
        form = st.radio(t("Input format", "Kirish formati"), forms, horizontal=True,
                        key="rsa_form", format_func=forms.__getitem__)
        values = _rsa_values(mode, form, public[1])
    key = public if mode == "encrypt" else private
    with output, st.container(border=True):
        st.subheader(t("Result", "Natija"))
        if values is not None and form == "text" and mode == "encrypt":
            raw = st.session_state["rsa_plaintext"]
            result_block(t("Ciphertext integers", "Shifrmatn sonlari"),
                         ", ".join(map(str, encrypt(key, raw))))
        elif values is not None and form == "text":
            try:
                result_block(t("Decoded plaintext", "Tiklangan ochiq matn"), decrypt(key, values))
            except ValueError:
                st.error(t("These values do not decode to UTF-8 text with this key.",
                           "Bu qiymatlar tanlangan kalit bilan UTF-8 matniga aylantirilmaydi."))
                result_block(t("Decrypted integers", "Deshifrlangan sonlar"),
                             ", ".join(str(apply_key(key, value)) for value in values))
        elif values:
            result_block(t("Output integer", "Chiqish soni"), str(apply_key(key, values[0])))
    return RsaState(p, q, public, private, phi, key, values or [])


def rsa_visual(state: RsaState | None) -> None:
    st.header(t("Trace key generation and exponentiation", "Kalit hosil qilish va darajaga oshirishni kuzating"))
    if state is None:
        prompt_for_trace()
        return
    e, n = state.public
    d, _ = state.private
    st.latex(rf"n={state.p}\times {state.q}={n}\quad \varphi(n)={state.p - 1}\times {state.q - 1}={state.phi}")
    quotient = (e * d - 1) // state.phi
    st.latex(rf"{e}\times {d}={quotient}\times {state.phi}+1")
    st.caption(t("The final nonzero Euclidean remainder is 1, so the inverse exists.",
                 "Yevklid hisobidagi oxirgi noldan farqli qoldiq 1. Demak, teskari element mavjud."))
    table(
        [t("Dividend", "Bo‘linuvchi"), t("Divisor", "Bo‘luvchi"), t("Quotient", "Bo‘linma"), t("Remainder", "Qoldiq")],
        ((step.dividend, step.divisor, step.quotient, step.remainder) for step in euclid_trace(state.phi, e)),
        t("Euclidean divisions", "Yevklid bo‘lish amallari"),
    )
    with st.expander(t("How the remainder gives the private exponent",
                       "Qoldiqdan yopiq daraja ko‘rsatkichi qanday topiladi")):
        _, coefficient, multiple = extended_gcd(e, state.phi)
        st.write(t(
            "Work backward through the divisions to express the remainder 1 as a combination of e and φ(n).",
            "1 qoldiqni e va φ(n) kombinatsiyasi ko‘rinishida yozish uchun bo‘lish jadvali bo‘yicha orqaga qayting.",
        ))
        st.latex(rf"1=({coefficient})\times {e}+({multiple})\times {state.phi}")
        st.write(t(
            "Modulo φ(n), the second term is zero. Reduce the coefficient of e to get its positive inverse d.",
            "φ(n) modulida ikkinchi had nol bo‘ladi. e ning koeffitsiyentidan qoldiq olib, musbat teskari element d ni toping.",
        ))
        st.latex(rf"d={coefficient}\bmod {state.phi}={d}")
    if not state.values:
        prompt_for_trace()
        return
    st.subheader(t("Square-and-multiply", "Kvadratga oshirish va ko‘paytirish"))
    positions = range(len(state.values))
    index = st.selectbox(t("Value to trace", "Hisoblanadigan qiymat"), positions,
                         format_func=lambda pos: f"{pos + 1} · {state.values[pos]}", key="rsa_trace_index")
    value = state.values[index]
    exponent, modulus = state.key
    trace = power_trace(value, exponent, modulus)
    st.latex(rf"{value}^{{{exponent}}}\bmod {modulus}={trace[-1].result}")
    table(
        [t("Exponent bit", "Daraja biti"), t("Previous", "Oldingi"), t("Square mod n", "Kvadrat mod n"),
         t("After optional multiply", "Zarur ko‘paytirishdan keyin")],
        ((step.bit, step.previous, step.squared, step.result) for step in trace),
        t("Modular exponentiation steps", "Modul bo‘yicha darajaga oshirish qadamlari"),
    )


def sha_simulator() -> bytes:
    st.header(t("Hash a message", "Xabarni xeshlang"))
    controls, output = st.columns([3, 2], gap="large")
    with controls:
        st.button(t("Load worked example", "Yechilgan misolni yuklash"), key="sha_example",
                  on_click=load_example, args=({"sha_text": "abc"},))
        text = st.text_area(t("Message", "Xabar"), "abc", max_chars=256, key="sha_text")
        data = text.encode("utf-8")
        st.caption(t("Changing the message updates the digest. Try an empty message.",
                     "Xabar o‘zgarsa, xesh yangilanadi. Bo‘sh xabarni ham sinab ko‘ring."))
    with output, st.container(border=True):
        st.subheader(t("SHA-256 digest", "SHA-256 xeshi"))
        st.code(calculate_sha256(data), language=None, wrap_lines=True)
        st.caption(t(f"{len(data)} input bytes · 256 output bits", f"{len(data)} kirish bayti · 256 chiqish biti"))
    return data


def sha_visual(data: bytes) -> None:
    st.header(t("From bytes to digest", "Baytlardan xeshgacha"))
    trace = sha256_trace(data)
    st.subheader(t("UTF-8 and padding", "UTF-8 va to‘ldirish"))
    result_block(t("Input bytes (hex)", "Kirish baytlari (hex)"), data.hex(" "))
    zeros = len(trace.padded) - len(data) - 9
    st.write(t(
        f"Append 80 hex, {zeros} zero bytes, then the original {len(data) * 8}-bit length as eight big-endian bytes.",
        f"O‘n oltilik 80, {zeros} ta nol bayt, so‘ng {len(data) * 8} bitlik dastlabki uzunlikni katta baytdan boshlab sakkiz baytda yozing.",
    ))
    st.code(trace.padded[-8:].hex(" "), language=None)
    block_number = st.selectbox(t("512-bit block", "512 bitli blok"), range(len(trace.blocks)),
                                format_func=lambda index: str(index + 1), key="sha_block")
    block = trace.blocks[block_number]
    with st.expander(t("Show padded block and message schedule", "To‘ldirilgan blok va xabar jadvalini ko‘rsatish")):
        st.code(block.data.hex(" "), language=None, wrap_lines=True)
        st.caption(t("The first 16 words are block bytes grouped in fours. Words 16–63 combine earlier words.",
                     "Dastlabki 16 so‘z blokdagi to‘rttadan baytdir. 16–63-so‘zlar oldingi so‘zlardan hisoblanadi."))
        table(["t", "Wₜ (hex)"], ((index, f"{word:08x}") for index, word in enumerate(block.schedule)),
              t("Message schedule", "Xabar jadvali"))
    st.subheader(t("Compression round", "Siqish raundi"))
    round_number = st.slider(t("Round index", "Raund indeksi"), 0, 63, 0, key="sha_round")
    step = block.rounds[round_number]
    st.latex(r"\begin{aligned}T_1&=h+\Sigma_1(e)+\operatorname{Ch}(e,f,g)+K_t+W_t\\"
             r"T_2&=\Sigma_0(a)+\operatorname{Maj}(a,b,c)\end{aligned}\pmod{2^{32}}")
    st.caption(t(
        "Σ combines rotations. Ch selects bits from f or g using e; Maj takes the majority bit of a, b, and c.",
        "Σ siklik surishlarni birlashtiradi. Ch e ga qarab f yoki g bitlarini tanlaydi, Maj esa a, b va c bitlarining ko‘pchilik qiymatini oladi.",
    ))
    table(
        [t("Schedule word", "Jadval so‘zi"), t("Constant", "Doimiy"), "T₁", "T₂"],
        [[f"{step.word:08x}", f"{step.constant:08x}", f"{step.t1:08x}", f"{step.t2:08x}"]],
        t("Round terms in hexadecimal", "Raund hadlari o‘n oltilikda"),
    )
    st.caption(t("New a = T₁ + T₂ and new e = d + T₁ modulo 2³². The other registers shift one place.",
                 "Yangi a = T₁ + T₂ va yangi e = d + T₁ (2³² modulida). Boshqa registrlar bir o‘ringa siljiydi."))
    table(
        [t("Register", "Registr"), t("Before (hex)", "Oldin (hex)"), t("After (hex)", "Keyin (hex)")],
        ((name, f"{before:08x}", f"{after:08x}") for name, before, after in zip("abcdefgh", step.before, step.after)),
        t("Working registers", "Ishchi registrlar"),
    )
    st.subheader(t("Chaining value after this block", "Shu blokdan keyingi bog‘lanish qiymati"))
    st.caption(t("Add the registers from round 63 to the state that entered the block. The last block’s state is the digest.",
                 "63-raund registrlarini blokka kirgan holatga qo‘shing. Oxirgi blok holati xeshni beradi."))
    st.code(" ".join(f"{word:08x}" for word in block.output), language=None, wrap_lines=True)


@dataclass(frozen=True)
class AvalancheState:
    result: AvalancheResult
    bit: int


def avalanche_simulator() -> AvalancheState | None:
    st.header(t("Flip one input bit", "Kirishdagi bitta bitni almashtiring"))
    st.button(t("Load worked example", "Yechilgan misolni yuklash"), key="avalanche_example",
              on_click=load_example, args=({"avalanche_text": "abc", "avalanche_bit": 23},))
    text = st.text_area(t("Message", "Xabar"), "abc", max_chars=128, key="avalanche_text")
    data = text.encode("utf-8")
    if not data:
        st.info(t("Enter a message with at least one byte to flip a bit.",
                  "Bitni almashtirish uchun kamida bitta baytli xabar kiriting."))
        return None

    maximum = len(data) * 8 - 1
    # Keep the current selection only while it belongs to the current input.
    if "avalanche_bit" not in st.session_state:
        st.session_state.avalanche_bit = min(23, maximum)
    elif st.session_state.avalanche_bit > maximum:
        st.session_state.avalanche_bit = maximum
    bit = st.slider(t("Input bit index (0 = leftmost bit)", "Kirish biti indeksi (0 = eng chap bit)"),
                    0, maximum, key="avalanche_bit")
    result = avalanche(data, bit)
    first, second = st.columns(2)
    with first, st.container(border=True):
        st.subheader(t("Original", "Dastlabki"))
        st.code(result.original.hex(" "), language=None, wrap_lines=True)
        result_block(t("SHA-256 digest", "SHA-256 xeshi"), result.original_digest)
    with second, st.container(border=True):
        st.subheader(t("After one bit flip", "Bitta bit almashtirilgach"))
        st.code(result.modified.hex(" "), language=None, wrap_lines=True)
        result_block(t("SHA-256 digest", "SHA-256 xeshi"), result.modified_digest)
    st.caption(t("Input bytes are shown in hexadecimal. A bit flip can produce bytes that are not valid UTF-8.",
                 "Kirish baytlari o‘n oltilikda ko‘rsatilgan. Bitni almashtirish natijasida UTF-8 ga mos kelmaydigan baytlar paydo bo‘lishi mumkin."))
    return AvalancheState(result, bit)


def avalanche_visual(state: AvalancheState | None) -> None:
    st.header(t("Compare the 256 output bits", "256 ta chiqish bitini solishtiring"))
    if state is None:
        prompt_for_trace()
        return
    result = state.result
    byte, position = divmod(state.bit, 8)
    initial, modified = result.original[byte], result.modified[byte]
    mask = 1 << (7 - position)
    st.code(f"{initial:08b} XOR {mask:08b} = {modified:08b}", language=None)
    changed = set(result.changed_bits)
    st.metric(t("Hamming distance", "Hemming masofasi"), f"{len(changed)} / 256")
    st.progress(result.percentage / 100, text=t(f"{result.percentage:.1f}% of digest bits changed",
                                               f"Xesh bitlarining {result.percentage:.1f}% i o‘zgardi"))
    st.caption(t("Each tile shows the XOR at one output position. 1 = changed; 0 = unchanged.",
                 "Har bir katak bitta chiqish o‘rnining XOR qiymati. 1 = o‘zgargan, 0 = o‘zgarmagan."))
    original_bits = get_binary_hash(result.original_digest)
    modified_bits = get_binary_hash(result.modified_digest)
    tiles = []
    for index, (before, after) in enumerate(zip(original_bits, modified_bits)):
        is_changed = index in changed
        title = t(f"Bit {index}: {before} → {after}", f"{index}-bit: {before} → {after}")
        tiles.append(f'<span class="{"flipped" if is_changed else ""}" title="{escape(title)}">{int(is_changed)}</span>')
    st.html(f'<div class="bit-grid" aria-hidden="true">{"".join(tiles)}</div>')
    with st.expander(t("Read the digest comparison by byte", "Xeshlar taqqosini baytlar bo‘yicha o‘qish")):
        table(
            [t("Byte index", "Bayt indeksi"), t("Original", "Dastlabki"), t("Modified", "O‘zgargan"), "XOR"],
            ((index // 8, original_bits[index:index + 8], modified_bits[index:index + 8],
              f"{int(original_bits[index:index + 8], 2) ^ int(modified_bits[index:index + 8], 2):08b}")
             for index in range(0, 256, 8)),
            t("Digest bits by byte", "Xesh bitlari baytlar bo‘yicha"),
        )


LABS = {
    "caesar": (classical_simulator, classical_visual),
    "vigenere": (lambda: classical_simulator(vigenere=True), classical_visual),
    "rsa": (rsa_simulator, rsa_visual),
    "sha256": (sha_simulator, sha_visual),
    "avalanche": (avalanche_simulator, avalanche_visual),
}
