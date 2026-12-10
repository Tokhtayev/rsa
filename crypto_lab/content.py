"""Bilingual lesson copy, examples, and practice questions."""

from dataclasses import dataclass

Pair = tuple[str, str]


@dataclass(frozen=True)
class Question:
    prompt: Pair
    choices: tuple[Pair, ...]
    answer: int
    explanation: Pair


@dataclass(frozen=True)
class Lesson:
    title: Pair
    category: Pair
    summary: Pair
    theory: Pair
    formula: str
    use_case: Pair
    worked: tuple[Pair, ...]
    questions: tuple[Question, ...]
    accent: str
    mark: str


LESSONS = {
    "caesar": Lesson(
        ("Caesar Cipher", "Sezar shifri"),
        ("Classical cipher", "Klassik shifr"),
        ("Shift an alphabet and see modular arithmetic in action.",
         "Alifboni siljiting va modul bo‘yicha arifmetikani amalda ko‘ring."),
        ("Number A–Z from 0 to 25. Add the same shift to each letter for encryption and subtract it for decryption. Modulo 26 means taking the remainder in 0–25, so the alphabet wraps from Z back to A. In this lab, other characters stay as typed.",
         "A–Z harflariga 0 dan 25 gacha raqam bering. Shifrlashda har bir harfga bir xil siljishni qo‘shing, deshifrlashda esa ayiring. 26 modulida qoldiq 0–25 oralig‘ida bo‘ladi, shuning uchun Z dan so‘ng A keladi. Laboratoriyada boshqa belgilar o‘zgarishsiz qoladi."),
        r"C=(P+k)\bmod 26\qquad P=(C-k)\bmod 26",
        ("Caesar used letter shifts for correspondence. Today, ROT13 is used in puzzles and to hide spoilers from casual reading. The small set of possible shifts makes it unsuitable for confidentiality.",
         "Sezar yozishmalarida harflarni siljitgan. Bugun ROT13 boshqotirmalarda va spoilerlarni bir qarashda ko‘rinmaydigan qilishda ishlatiladi. Siljishlar soni kichik bo‘lgani uchun ushbu usul maxfiylikni ta’minlamaydi."),
        (
            ("Start with HELLO and a shift of 3.", "HELLO matni va 3 qadamli siljishdan boshlang."),
            ("H has index 7. Add 3 to get 10, the index of K.", "H ning indeksi 7. Unga 3 ni qo‘shing. 10 — K ning indeksi."),
            ("The indexes 7, 4, 11, 11, 14 become 10, 7, 14, 14, 17. Read the result as KHOOR.",
             "7, 4, 11, 11, 14 indekslari 10, 7, 14, 14, 17 ga aylanadi. Natijani KHOOR deb o‘qing."),
            ("To recover H from K, subtract 3 from 10. To see wraparound, try Z with the same shift.",
             "K dan H ni tiklash uchun 10 dan 3 ni ayiring. Alifboning boshiga qaytishni ko‘rish uchun shu siljishni Z ga qo‘llang."),
        ),
        (
            Question(("What is Z encrypted with a shift of 3?", "Z harfi 3 qadamga siljisa, qaysi harf chiqadi?"),
                     (("B", "B"), ("C", "C"), ("D", "D")), 1,
                     ("Z = 25, and 28 mod 26 = 2, which maps to C.", "Z = 25, 28 mod 26 = 2, ya’ni C.")),
            Question(("How do you undo a shift of 3?", "3 qadamli siljishni qanday bekor qilasiz?"),
                     (("Subtract 3 modulo 26", "26 modulida 3 ni ayirish"), ("Add 3 again", "Yana 3 ni qo‘shish"), ("Divide by 3", "3 ga bo‘lish")), 0,
                     ("Subtraction reverses the addition while modulo keeps the index inside the alphabet.",
                      "Ayirish qo‘shish ta’sirini bekor qiladi, modul esa indeksni alifbo chegarasida saqlaydi.")),
        ),
        "mint", "A→D",
    ),
    "vigenere": Lesson(
        ("Vigenère Cipher", "Vijener shifri"),
        ("Classical cipher", "Klassik shifr"),
        ("Align a repeating keyword with a message and trace each shift.",
         "Takrorlanuvchi kalit so‘zni matnga moslang va har bir siljishni kuzating."),
        ("A keyword supplies a different Caesar shift at each position. A means a shift of 0, B means 1, and so on. Repeat the keyword until all A–Z letters have a shift. Spaces, punctuation, and other characters stay in place and consume no key letter.",
         "Kalit so‘z har bir o‘ringa alohida Sezar siljishini beradi. A nol qadamni, B bir qadamni bildiradi va hokazo. Har bir A–Z harfiga siljish mos kelguncha kalitni takrorlang. Bo‘sh joylar, tinish belgilari va boshqa belgilar o‘z o‘rnida qoladi, ular uchun kalit harfi ishlatilmaydi."),
        r"C_i=(P_i+K_i)\bmod 26\qquad P_i=(C_i-K_i)\bmod 26",
        ("Polyalphabetic ciphers were used in historical correspondence, and Vigenère is still common in puzzles. A repeating key leaves statistical patterns, so use a modern authenticated cipher to protect real messages.",
         "Ko‘p alifboli shifrlar tarixiy yozishmalarda ishlatilgan, Vijener shifri esa bugun ham boshqotirmalarda uchraydi. Takroriy kalit statistik iz qoldiradi, shuning uchun haqiqiy xabarlarni himoya qilishda autentifikatsiyalangan zamonaviy shifrni qo‘llang."),
        (
            ("Write ATTACK AT DAWN and align the repeating keyword LEMON as LEMONL EM ONLE.",
             "ATTACK AT DAWN matniga takrorlanuvchi LEMON kalitini LEMONL EM ONLE ko‘rinishida moslang."),
            ("A = 0 and L = 11, so the first output is L. T = 19 and E = 4, giving X at index 23.",
             "A = 0 va L = 11, shuning uchun birinchi natija L. T = 19 va E = 4 bo‘lganda 23-indeksdagi X chiqadi."),
            ("Apply each shift to get LXFOPV EF RNHR. Decryption subtracts the same shifts in the same order.",
             "Har bir siljishni qo‘llab, LXFOPV EF RNHR ni oling. Deshifrlashda ayni siljishlar ayni tartibda ayiriladi."),
        ),
        (
            Question(("Encrypt A!A with the key BC. What is the result?", "A!A matnini BC kaliti bilan shifrlang. Natija qanday?"),
                     (("B!B", "B!B"), ("B!C", "B!C"), ("C!B", "C!B")), 1,
                     ("The exclamation mark uses no key letter. The two A letters use B and C respectively.",
                      "Undov belgisi kalit harfini ishlatmaydi. Birinchi A uchun B, ikkinchisi uchun C ishlatiladi.")),
            Question(("Which key letter leaves a plaintext letter unchanged?", "Kalitning qaysi harfi matn harfini o‘zgarishsiz qoldiradi?"),
                     (("A", "A"), ("M", "M"), ("Z", "Z")), 0,
                     ("A represents the shift 0.", "A nol qadamga siljishni bildiradi.")),
        ),
        "blue", "KEY",
    ),
    "rsa": Lesson(
        ("RSA", "RSA"),
        ("Public-key cryptography", "Ochiq kalitli kriptografiya"),
        ("Build a key pair from two primes and follow modular exponentiation.",
         "Ikki tub sondan kalit juftligini tuzing va modul bo‘yicha darajaga oshirishni kuzating."),
        ("Multiply two distinct primes to obtain n. For these primes, φ(n) counts the numbers below n that are coprime to it. Choose e coprime with φ(n), so the extended Euclidean algorithm can find d, its multiplicative inverse modulo φ(n). The two exponents reverse each other's effect on the message representative.",
         "Ikki har xil tub sonni ko‘paytirib n ni oling. Bu tub sonlar uchun φ(n) n dan kichik va u bilan o‘zaro tub sonlarni sanaydi. φ(n) bilan o‘zaro tub e ni tanlang. Shunda kengaytirilgan Yevklid algoritmi e ning φ(n) modulidagi teskari elementi d ni topadi. Ikki daraja ko‘rsatkichi xabar soniga bir-biriga teskari ta’sir qiladi."),
        r"n=pq\quad \varphi(n)=(p-1)(q-1)\quad e d \equiv 1\pmod{\varphi(n)}",
        ("RSA signatures are used in some certificates. Where RSA encryption is used, vetted implementations use schemes such as RSA-OAEP, typically to protect a symmetric key. This lab uses tiny primes and raw textbook RSA for arithmetic practice. Keep real keys and sensitive messages out of it.",
         "RSA imzolari ayrim sertifikatlarda ishlatiladi. RSA orqali shifrlashda sinalgan kutubxonalar odatda simmetrik kalitni himoyalash uchun RSA-OAEP kabi sxemalarni qo‘llaydi. Bu laboratoriyadagi kichik tub sonlar va darslik RSA si hisoblash mashqi uchun. Haqiqiy kalit yoki maxfiy xabarlarni kiritmang."),
        (
            ("Choose p = 61 and q = 53. Then n = 3233 and φ(n) = 60 × 52 = 3120.",
             "p = 61 va q = 53 ni tanlang. U holda n = 3233 va φ(n) = 60 × 52 = 3120."),
            ("Choose e = 17. The extended Euclidean algorithm gives d = 2753 because 17 × 2753 = 15 × 3120 + 1.",
             "e = 17 ni tanlang. Kengaytirilgan Yevklid algoritmi d = 2753 ni beradi, chunki 17 × 2753 = 15 × 3120 + 1."),
            ("The UTF-8 byte for A is 65. Compute 65¹⁷ mod 3233 = 2790; then 2790²⁷⁵³ mod 3233 = 65.",
             "A ning UTF-8 bayti 65. Avval 65¹⁷ mod 3233 = 2790, keyin 2790²⁷⁵³ mod 3233 = 65 ni hisoblang."),
            ("The visual trace starts from 1 and processes the exponent in binary. Square for every bit; multiply by the base when the bit is 1.",
             "Ko‘rgazmali hisob 1 dan boshlanadi va daraja ko‘rsatkichining ikkilik bitlarini ko‘rib chiqadi. Har bir bitda kvadratga oshiring, bit 1 bo‘lsa asosga ham ko‘paytiring."),
        ),
        (
            Question(("Which condition must the public exponent e satisfy?", "Ochiq daraja ko‘rsatkichi e qaysi shartni bajarishi kerak?"),
                     (("e divides n", "e soni n ni bo‘ladi"), ("gcd(e, φ(n)) = 1", "EKUB(e, φ(n)) = 1"), ("e = φ(n)", "e = φ(n)")), 1,
                     ("Coprime numbers give e a multiplicative inverse modulo φ(n), which is the decryption exponent d.",
                      "e va φ(n) o‘zaro tub bo‘lsa, e ning φ(n) modulidagi teskari elementi mavjud. U deshifrlash ko‘rsatkichi d bo‘ladi.")),
            Question(("Why must the input integer be smaller than n?", "Nega kirish soni n dan kichik bo‘lishi kerak?"),
                     (("Values separated by n have the same remainder", "Farqi n ga teng sonlarning qoldig‘i bir xil"), ("The exponent is always smaller than the input", "Daraja ko‘rsatkichi doim kirish sonidan kichik"), ("Multiplication requires odd inputs", "Ko‘paytirish uchun toq sonlar kerak")), 0,
                     ("Reduction modulo n maps different integers to the same residue. The lesson uses a single representative in 0 through n − 1.",
                      "n modulida turli butun sonlar bir xil qoldiq berishi mumkin. Darsda 0 dan n − 1 gacha bo‘lgan yagona vakil ishlatiladi.")),
        ),
        "violet", "p×q",
    ),
    "sha256": Lesson(
        ("SHA-256", "SHA-256"),
        ("Cryptographic hashing", "Kriptografik xeshlash"),
        ("Follow UTF-8 bytes through padding, the message schedule, and compression.",
         "UTF-8 baytlarini to‘ldirish, xabar jadvali va siqish bosqichlarida kuzating."),
        ("SHA-256 maps any byte sequence to a 256-bit digest. Append a 1 bit, then zeros, then the original length in 64 bits. Each 512-bit block starts with 16 words of 32 bits. Rotations, shifts, XOR, and addition expand them into 64 words. The compression function mixes one word per round into eight registers, then adds the final registers to the previous state.",
         "SHA-256 istalgan baytlar ketma-ketligidan 256 bitli xesh hosil qiladi. Oxiriga 1 biti, so‘ng nollar va dastlabki uzunlikning 64 bitli yozuvini qo‘shing. Har bir 512 bitli blok 32 bitdan iborat 16 ta so‘zdan boshlanadi. Siklik surish, siljitish, XOR va qo‘shish ularni 64 ta so‘zga kengaytiradi. Siqish funksiyasi har bir raundda bitta so‘zni sakkiz registrga aralashtiradi, so‘ng yakuniy registrlar oldingi holatga qo‘shiladi."),
        r"T_1=h+\Sigma_1(e)+\operatorname{Ch}(e,f,g)+K_t+W_t\quad\pmod{2^{32}}",
        ("Compare a downloaded file's SHA-256 with a digest obtained from a trusted release channel to check integrity. A digest by itself provides no source authentication. Password storage calls for a salted password-hashing function such as Argon2id.",
         "Yuklangan fayl yaxlitligini tekshirish uchun uning SHA-256 xeshini ishonchli nashr kanalidagi xesh bilan solishtiring. Xeshning o‘zi manbani tasdiqlamaydi. Parollarni saqlash uchun Argon2id kabi salt ishlatuvchi parol xeshlash funksiyasi kerak."),
        (
            ("Encode abc as the hexadecimal bytes 61 62 63. The original length is 24 bits.",
             "abc ni 61 62 63 o‘n oltilik baytlarga kodlang. Dastlabki uzunlik 24 bit."),
            ("Append 80 in hexadecimal, then 52 zero bytes and the eight-byte big-endian length ending in 18 (hex). This fills one 64-byte block.",
             "O‘n oltilik 80, keyin 52 ta nol bayt va oxiri 18 bilan tugaydigan sakkiz baytli uzunlikni katta baytdan boshlab yozing. Shu bilan bitta 64 baytli blok to‘ladi."),
            ("The first schedule word is 61626380. In round 0 it combines with K₀ = 428a2f98 and the initial state to give T₁ = 54da50e8.",
             "Jadvaldagi birinchi so‘z 61626380. 0-raundda u K₀ = 428a2f98 va dastlabki holat bilan birlashib T₁ = 54da50e8 ni beradi."),
            ("After all 64 rounds and the final state addition, the digest begins ba7816bf and ends f20015ad.",
             "64 raund va yakuniy holat qo‘shilishidan so‘ng xesh ba7816bf bilan boshlanib f20015ad bilan tugaydi."),
        ),
        (
            Question(("How long is the SHA-256 digest of an empty message?", "Bo‘sh xabarning SHA-256 xeshi necha bit?"),
                     (("0 bits", "0 bit"), ("256 bits", "256 bit"), ("512 bits", "512 bit")), 1,
                     ("Padding produces a block even for empty input. The digest always comprises eight 32-bit words.",
                      "To‘ldirish bo‘sh kirish uchun ham blok hosil qiladi. Xesh doim sakkizta 32 bitli so‘zdan iborat.")),
            Question(("What does the final 64-bit padding field store?", "To‘ldirishning oxirgi 64 bitli maydoni nimani saqlaydi?"),
                     (("The original input length in bits", "Kirishning bitlardagi dastlabki uzunligi"), ("The number of rounds", "Raundlar soni"), ("The digest length", "Xesh uzunligi")), 0,
                     ("For abc, the length field is 24 decimal, or 18 hexadecimal.", "abc uchun uzunlik o‘nlikda 24, o‘n oltilikda 18 bo‘ladi.")),
        ),
        "amber", "#256",
    ),
    "avalanche": Lesson(
        ("Avalanche Effect", "Ko‘chki effekti"),
        ("Hash analysis", "Xesh tahlili"),
        ("Flip one input bit and measure how the SHA-256 digest changes.",
         "Kirishdagi bitta bitni almashtiring va SHA-256 xeshi qanchalik o‘zgarishini o‘lchang."),
        ("Flip exactly one bit in the UTF-8 bytes. XOR the two 256-bit digests: equal bits leave 0, and differing bits leave 1. Counting the ones gives the Hamming distance. Strong diffusion tends to change about half the output bits across many trials; individual results vary.",
         "UTF-8 baytlarida aynan bitta bitni almashtiring. Ikki 256 bitli xeshga XOR ni qo‘llang: teng bitlar 0, farqli bitlar 1 beradi. Birlar soni Hemming masofasini beradi. Yaxshi diffuziyada ko‘p tajribada chiqish bitlarining taxminan yarmi o‘zgaradi, alohida tajribalar esa turlicha natija beradi."),
        r"d_H(x,y)=\operatorname{popcount}(x\oplus y)\qquad \% = 100\,d_H/256",
        ("Engineers measure diffusion while evaluating hash and cipher designs. An avalanche experiment offers evidence about diffusion. Collision resistance and overall security require separate analysis.",
         "Muhandislar xesh va shifrlarni baholashda diffuziyani o‘lchaydilar. Ko‘chki tajribasi diffuziya haqida ma’lumot beradi. Kolliziyalarga chidamlilik va umumiy xavfsizlik alohida tahlilni talab qiladi."),
        (
            ("Encode abc as 61 62 63. At bit index 23, toggle the least significant bit of the final byte.",
             "abc ni 61 62 63 ko‘rinishida kodlang. 23-indeksdagi bitni, ya’ni oxirgi baytning eng kichik razryadini almashtiring."),
            ("63 hex is 01100011; XOR with 00000001 gives 01100010, or 62 hex. The modified bytes spell abb.",
             "O‘n oltilik 63 ikkilikda 01100011. 00000001 bilan XOR qilinganda 01100010, ya’ni o‘n oltilik 62 chiqadi. O‘zgargan baytlar abb ni beradi."),
            ("Hash both byte strings. Their XOR contains 124 ones, so 124 of 256 digest bits changed (48.4%).",
             "Ikkala baytlar ketma-ketligini xeshlang. Xeshlar XOR ida 124 ta bir chiqadi: 256 bitdan 124 tasi (48,4%) o‘zgargan."),
        ),
        (
            Question(("What does a Hamming distance of 128 mean for two SHA-256 digests?", "Ikki SHA-256 xeshining Hemming masofasi 128 bo‘lsa, bu nimani anglatadi?"),
                     (("128 input bytes changed", "128 kirish bayti o‘zgardi"), ("Exactly half of the output bits differ", "Chiqish bitlarining aynan yarmi farq qiladi"), ("Both digests are the same", "Ikkala xesh bir xil")), 1,
                     ("Hamming distance counts differing output positions. Here 128 / 256 = 50%.",
                      "Hemming masofasi chiqishdagi farqli o‘rinlarni sanaydi. Bu yerda 128 / 256 = 50%.")),
            Question(("When one input bit flips, must exactly 128 output bits change every time?",
                      "Bitta kirish biti o‘zgarsa, har safar aynan 128 ta chiqish biti o‘zgarishi shartmi?"),
                     (("Yes, always", "Ha, har safar"), ("Only for empty input", "Faqat bo‘sh kirishda"), ("No, results vary between trials", "Yo‘q, natija tajribaga qarab o‘zgaradi")), 2,
                     ("About half is an average tendency across trials. The measured distance depends on the chosen input and bit.",
                      "Taxminan yarmi — ko‘p tajribadagi o‘rtacha moyillik. Masofa tanlangan kirish va bitga bog‘liq.")),
        ),
        "rose", "Δbit",
    ),
}
