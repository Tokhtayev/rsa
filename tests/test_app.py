import unittest
from pathlib import Path

from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parents[1]
LESSON_SECTIONS = ["Theory", "Worked example", "Simulator", "Visual trace", "Practice"]


class AppSmokeTest(unittest.TestCase):
    def lesson(self, slug, language="en"):
        source = (
            "from crypto_lab.ui import setup, lesson_page\n"
            "from crypto_lab.simulators import LABS\n"
            f"setup()\nlesson_page({slug!r}, *LABS[{slug!r}])"
        )
        app = AppTest.from_string(source)
        app.query_params["lang"] = language
        return self.run_app(app)

    def run_app(self, app):
        app.run(timeout=15)
        self.assertFalse(app.exception, app.exception)
        return app

    def code(self, app):
        return [element.value for element in app.get("code")]

    def test_dashboard_language_switch(self):
        app = self.run_app(AppTest.from_file(str(ROOT / "main.py")))
        self.assertEqual(app.header[0].value, "Explore the labs")
        app.selectbox(key="language_choice").select("uz")
        self.run_app(app)
        self.assertEqual(app.header[0].value, "Laboratoriyalarni o‘rganing")
        self.assertEqual(app.query_params["lang"], "uz")

    def test_all_lessons_have_five_sections_in_both_languages(self):
        for slug in ("caesar", "vigenere", "rsa", "sha256", "avalanche"):
            for language, labels in (
                ("en", LESSON_SECTIONS),
                ("uz", ["Nazariya", "Yechilgan misol", "Simulyator", "Ko‘rgazmali hisob", "Mashqlar"]),
            ):
                with self.subTest(slug=slug, language=language):
                    app = self.lesson(slug, language)
                    self.assertEqual([tab.label for tab in app.tabs], labels)

    def test_caesar_decryption_and_example_reset(self):
        app = self.lesson("caesar")
        self.assertIn("KHOOR", self.code(app))
        app.radio(key="caesar_mode").set_value("decrypt")
        app.text_area(key="caesar_text").set_value("KHOOR")
        self.run_app(app)
        self.assertIn("HELLO", self.code(app))
        app.button(key="caesar_example").click()
        self.run_app(app)
        self.assertIn("KHOOR", self.code(app))

    def test_vigenere_validation_is_translated(self):
        app = self.lesson("vigenere", "uz")
        self.assertIn("LXFOPV EF RNHR", self.code(app))
        app.text_input(key="vigenere_key").set_value("")
        self.run_app(app)
        self.assertIn("Faqat A–Z", app.error[0].value)

    def test_rsa_switches_between_encrypt_and_decrypt(self):
        app = self.lesson("rsa")
        self.assertIn("2790", self.code(app))
        app.radio(key="rsa_mode").set_value("decrypt")
        self.run_app(app)
        self.assertIn("65", self.code(app))
        app.radio(key="rsa_form").set_value("text")
        self.run_app(app)
        self.assertIn("A", self.code(app))
        app.text_area(key="rsa_ciphertext").set_value("3233")
        self.run_app(app)
        self.assertIn("between 0 and 3232", app.error[0].value)

    def test_sha_empty_message_and_round_selection(self):
        app = self.lesson("sha256")
        self.assertIn("ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad", self.code(app))
        app.text_area(key="sha_text").set_value("")
        app.slider(key="sha_round").set_value(63)
        self.run_app(app)
        self.assertIn("e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855", self.code(app))

    def test_avalanche_handles_shorter_and_empty_inputs(self):
        app = self.lesson("avalanche")
        self.assertEqual(app.metric[0].value, "124 / 256")
        app.text_area(key="avalanche_text").set_value("a")
        self.run_app(app)
        self.assertLess(app.slider(key="avalanche_bit").value, 8)
        app.text_area(key="avalanche_text").set_value("")
        self.run_app(app)
        self.assertTrue(any("at least one byte" in message.value for message in app.info))

    def test_quiz_explains_correct_and_incorrect_answers(self):
        app = self.lesson("caesar")
        choice = app.radio(key="caesar_question_0")
        choice.set_value(0)
        app.button(key="caesar_question_0_check").click()
        self.run_app(app)
        self.assertEqual(app.error[0].value, "Try again.")
        self.assertTrue(any("28 mod 26" in element.value for element in app.markdown))
        app.radio(key="caesar_question_0").set_value(1)
        app.button(key="caesar_question_0_check").click()
        self.run_app(app)
        self.assertEqual(app.success[0].value, "Correct.")


if __name__ == "__main__":
    unittest.main()
