# Crypto-Lab

Crypto-Lab is a bilingual Streamlit application for university students learning cryptography. Each lab introduces the math, walks through a worked example, lets students change the inputs, visualizes the calculation, and checks understanding with explanations. Choose **English** or **O‘zbekcha** from the sidebar.

**O‘zbekcha.** Crypto-Lab kriptografiyani endi o‘rganayotgan talabalar uchun interaktiv laboratoriya. Har bir mavzuda nazariya, yechilgan misol, simulyator, ko‘rgazmali hisob va izohli mashqlar bor. Tilni yon paneldan tanlang.

## Learning labs

| Lab | What students can explore | Application |
| --- | --- | --- |
| Caesar cipher | Encrypt or decrypt with a fixed shift, align two alphabets, and trace the remainder for each letter. | Historical correspondence, puzzles, and ROT13 spoiler hiding. |
| Vigenère cipher | Repeat a keyword across the message, inspect each letter's shift, and reverse the calculation. | Historical polyalphabetic ciphers and modern puzzle design. |
| RSA | Choose primes and a public exponent, find the private exponent, and follow square-and-multiply for a selected integer or byte. | RSA signatures in some certificates and RSA-OAEP for encrypting key material in systems that use RSA encryption. |
| SHA-256 | Hash UTF-8 text, including the empty message. Inspect padding, the message schedule, the state at any compression round, and the chaining value. | Verify downloaded data against a digest obtained from a trusted release channel. |
| Avalanche effect | Flip one selected input bit, compare the digest bytes, and measure Hamming distance in a 256-bit grid. | Evaluate diffusion when studying hash or cipher designs. |

Caesar and Vigenère use the 26-letter Latin alphabet. They preserve case and leave other characters in place. For Vigenère, characters outside A–Z consume no key letter.

The RSA lab uses small, distinct primes and raw textbook exponentiation. Its sample keys and messages are for learning. Production applications need vetted cryptographic libraries and protocol-appropriate schemes, such as RSA-OAEP for RSA encryption. Use a dedicated salted password-hashing function such as Argon2id for passwords.

## Screenshots

![Crypto-Lab dashboard with five learning labs and a Caesar shift example](docs/screenshots/dashboard.png)

| Caesar cipher | Vigenère cipher |
| --- | --- |
| [![Caesar alphabet alignment and letter-by-letter shift calculations](docs/screenshots/caesar.png)](docs/screenshots/caesar.png) | [![Vigenère trace showing each keyword letter, shift, and output letter](docs/screenshots/vigenere.png)](docs/screenshots/vigenere.png) |

| RSA | SHA-256 |
| --- | --- |
| [![Textbook RSA key calculations and square-and-multiply trace](docs/screenshots/rsa.png)](docs/screenshots/rsa.png) | [![SHA-256 trace showing UTF-8 padding and compression registers](docs/screenshots/sha256.png)](docs/screenshots/sha256.png) |

| Avalanche effect | Uzbek mobile dashboard |
| --- | --- |
| [![Avalanche bit grid showing 124 of 256 digest bits changed](docs/screenshots/avalanche.png)](docs/screenshots/avalanche.png) | [![Crypto-Lab dashboard in Uzbek on a narrow mobile screen](docs/screenshots/mobile-uzbek.png)](docs/screenshots/mobile-uzbek.png) |

## Run locally

Use Python 3.11 and run these commands from this repository:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run main.py
```

On Windows PowerShell, activate with `.\.venv\Scripts\Activate.ps1`. The app normally opens on port 8501. It requires no credentials, database, API key, or paid dependency.

## Tests

```bash
python -m unittest discover -s tests -v
```

Calculation tests use published or reproducible vectors, validate round trips and error paths, compare the SHA-256 trace with `hashlib` across block boundaries, and measure one-bit input changes directly. Streamlit smoke tests cover both languages, the simulator results, and quiz feedback. GitHub Actions runs the suite on pull requests and pushes to `main`.

## Streamlit Community Cloud

1. Connect your GitHub account in Streamlit Community Cloud and select **Create app**.
2. Pick the repository and the approved branch. Use `main.py` as the entry point.
3. In **Advanced settings**, select Python 3.11. Leave secrets empty. Community Cloud installs `requirements.txt` and reads `.streamlit/config.toml`.
4. After publishing is approved, deploy and verify the dashboard, one simulator, and the language switch in the deployed app.

[Streamlit Community Cloud deployment documentation](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app)

## Project structure

- `main.py` registers the dashboard and lab routes.
- `crypto_lab/content.py` defines bilingual lessons and quizzes.
- `crypto_lab/ui.py` and `crypto_lab/simulators.py` render the learning flow and connect controls to calculations.
- `logic/` contains pure Python calculations and traces. The displayed SHA-256 digest comes from `hashlib`; the separate trace exposes the internal steps for learning.
- `tests/` contains calculation tests and Streamlit smoke tests.

[SHA-256 specification (NIST FIPS 180-4)](https://csrc.nist.gov/pubs/fips/180-4/upd1/final)
