"""Shared shell, navigation, lesson sections, and accessible visual primitives."""

from collections.abc import Callable, Iterable
from html import escape
from pathlib import Path

import streamlit as st

from crypto_lab.content import LESSONS, Lesson, Pair

ROOT = Path(__file__).resolve().parents[1]
LANGUAGES = {"en": "English", "uz": "O‘zbekcha"}
ROUTES = {
    "caesar": "Classical_Ciphers",
    "vigenere": "vigenere",
    "rsa": "Asymmetric_RSA",
    "sha256": "Hash_Functions",
    "avalanche": "avalanche",
}
SECTIONS = (
    ("Theory", "Nazariya"),
    ("Worked example", "Yechilgan misol"),
    ("Simulator", "Simulyator"),
    ("Visual trace", "Ko‘rgazmali hisob"),
    ("Practice", "Mashqlar"),
)


def locale() -> str:
    return st.session_state.get("lab_language", "en")


def tr(pair: Pair) -> str:
    return pair[1] if locale() == "uz" else pair[0]


def t(english: str, uzbek: str) -> str:
    return tr((english, uzbek))


def _change_language() -> None:
    code = st.session_state["language_choice"]
    st.session_state["lab_language"] = code
    st.query_params["lang"] = code


def setup() -> None:
    st.set_page_config(
        page_title="Crypto-Lab",
        page_icon="🔐",
        layout="wide",
        initial_sidebar_state="auto",
    )
    st.html(ROOT / "style.css")
    if "lab_language" not in st.session_state:
        code = st.query_params.get("lang", "en")
        st.session_state["lab_language"] = code if code in LANGUAGES else "en"
    language = "uz" if locale() == "uz" else "en"
    st.html(f'<script>document.documentElement.lang = "{language}";</script>',
            unsafe_allow_javascript=True)


def shell(pages: dict[str, st.Page]) -> None:
    current_url = st.query_params.get("lang")
    if current_url != locale():
        st.query_params["lang"] = locale()

    with st.sidebar:
        st.html(
            '<div class="sidebar-brand"><span class="brand-mark" aria-hidden="true">⟐</span>'
            '<div><strong>Crypto-Lab</strong>'
            f'<small>{t("Cryptography studio", "Kriptografiya studiyasi")}</small></div></div>'
        )
        st.caption(t("WORKSPACE", "ISH MAYDONI"))
        st.page_link(pages["home"], label=t("Overview", "Umumiy ko‘rinish"), icon=":material/dashboard:")
        st.caption(t("LEARNING LABS", "O‘QUV LABORATORIYALARI"))
        icons = ("swap_horiz", "key", "lock", "fingerprint", "grid_view")
        for (slug, lesson), icon in zip(LESSONS.items(), icons):
            st.page_link(pages[slug], label=tr(lesson.title), icon=f":material/{icon}:")
        st.divider()
        if "language_choice" not in st.session_state:
            st.session_state.language_choice = locale()
        st.selectbox(
            t("Language", "Til"),
            LANGUAGES,
            key="language_choice",
            format_func=LANGUAGES.__getitem__,
            on_change=_change_language,
        )


def hero(lesson: Lesson) -> None:
    st.html(
        f'<section class="lesson-hero accent-{lesson.accent}" lang="{locale()}">'
        f'<div><div class="eyebrow">{escape(tr(lesson.category))}</div>'
        f'<h1>{escape(tr(lesson.title))}</h1>'
        f'<p>{escape(tr(lesson.summary))}</p></div>'
        f'<div class="lesson-mark" aria-hidden="true">{escape(lesson.mark)}</div></section>'
    )


def lesson_page(
    slug: str, simulator: Callable[[], object], visual: Callable[[object], None]
) -> None:
    lesson = LESSONS[slug]
    hero(lesson)
    if slug == "rsa":
        st.warning(t(
            "Textbook RSA for learning. Use sample messages and these demonstration keys only.",
            "O‘rganish uchun darslik RSA si. Faqat namunaviy xabarlar va ushbu namoyish kalitlaridan foydalaning.",
        ))

    theory, example, interaction, trace, practice = st.tabs([tr(section) for section in SECTIONS])
    with theory:
        st.header(t("Mathematical foundations", "Matematik asoslar"))
        st.write(tr(lesson.theory))
        with st.container(border=True):
            st.latex(lesson.formula)
        st.subheader(t("Where it is used", "Qayerda ishlatiladi"))
        st.write(tr(lesson.use_case))
    with example:
        st.header(t("Follow the calculation", "Hisoblashni kuzating"))
        for number, step in enumerate(lesson.worked, 1):
            st.markdown(f"**{number}.** {tr(step)}")
        st.info(t("Open the simulator to try these values or change one input.",
                  "Shu qiymatlarni sinash yoki bittasini o‘zgartirish uchun simulyatorni oching."))
    with interaction:
        state = simulator()
    with trace:
        visual(state)
    with practice:
        quiz(slug, lesson)


def quiz(slug: str, lesson: Lesson) -> None:
    st.header(t("Check your understanding", "Bilimingizni tekshiring"))
    st.write(t("Choose an answer, then check the reasoning.", "Javobni tanlang, keyin izohni tekshiring."))
    for index, question in enumerate(lesson.questions):
        with st.container(border=True):
            key = f"{slug}_question_{index}"
            labels = tuple(tr(option) for option in question.choices)
            choice = st.radio(tr(question.prompt), range(len(labels)), index=None,
                              format_func=labels.__getitem__, key=key)
            if st.button(t("Check answer", "Javobni tekshirish"), key=f"{key}_check"):
                st.session_state[f"{key}_checked"] = choice
            if f"{key}_checked" in st.session_state and st.session_state[f"{key}_checked"] == choice:
                if choice is None:
                    st.warning(t("Choose an answer first.", "Avval javobni tanlang."))
                elif choice == question.answer:
                    st.success(t("Correct.", "To‘g‘ri."))
                    st.write(tr(question.explanation))
                else:
                    st.error(t("Try again.", "Yana urinib ko‘ring."))
                    st.write(tr(question.explanation))


def table(headers: Iterable[str], rows: Iterable[Iterable[object]], label: str) -> None:
    """Use a semantic table with a keyboard-scrollable container."""
    heading = "".join(f'<th scope="col">{escape(header)}</th>' for header in headers)
    cells = []
    for row in rows:
        rendered = "".join(f"<td>{escape(str(cell))}</td>" for cell in row)
        cells.append(f"<tr>{rendered}</tr>")
    st.html(
        f'<div class="trace-table" lang="{locale()}" role="region" aria-label="{escape(label)}" tabindex="0">'
        f'<table aria-label="{escape(label)}"><thead><tr>{heading}</tr></thead>'
        f'<tbody>{"".join(cells)}</tbody></table></div>'
    )


def dashboard() -> None:
    title = t("Cryptography Lab", "Kriptografiya laboratoriyasi")
    lead = t(
        "Explore the math behind classical ciphers, RSA, and SHA-256. Work through an example, change the inputs, and trace what happens.",
        "Klassik shifrlar, RSA va SHA-256 ortidagi matematikani o‘rganing. Misolni yeching, kirish qiymatlarini o‘zgartiring va natijani kuzating.",
    )
    start = t("Start with Caesar", "Sezar shifridan boshlang")
    trace_title = t("Caesar shift", "Sezar siljishi")
    st.html(f"""
        <section class="overview-hero" lang="{locale()}">
          <div class="hero-copy">
            <div class="eyebrow"><span aria-hidden="true"></span>{t("Interactive learning studio", "Interaktiv o‘quv studiyasi")}</div>
            <h1>{title}</h1>
            <p>{lead}</p>
            <a class="hero-action" href="./{ROUTES["caesar"]}?lang={locale()}" target="_self">{start}<span aria-hidden="true">→</span></a>
          </div>
          <div class="hero-diagram" aria-hidden="true">
            <div class="diagram-display">
              <div class="diagram-title"><span></span>{trace_title}<code>mod 26</code></div>
              <div class="diagram-label">{t("INPUT", "KIRISH")}</div>
              <div class="diagram-letters"><span>H</span><span>E</span><span>L</span><span>L</span><span>O</span></div>
              <div class="diagram-shift"><span></span><code>+03</code><span></span></div>
              <div class="diagram-label">{t("OUTPUT", "CHIQISH")}</div>
              <div class="diagram-letters diagram-output"><span>K</span><span>H</span><span>O</span><span>O</span><span>R</span></div>
            </div>
          </div>
        </section>
    """)
    st.header(t("Explore the labs", "Laboratoriyalarni o‘rganing"))
    cards = []
    for slug, lesson in LESSONS.items():
        cards.append(f"""
            <a class="lab-card accent-{lesson.accent}" href="./{ROUTES[slug]}?lang={locale()}" target="_self">
              <div class="lab-card-top"><span class="lab-mark" aria-hidden="true">{escape(lesson.mark)}</span>
              <span class="lab-arrow" aria-hidden="true">↗</span></div>
              <div class="lab-category">{escape(tr(lesson.category))}</div>
              <h3>{escape(tr(lesson.title))}</h3>
              <p>{escape(tr(lesson.summary))}</p>
            </a>
        """)
    st.html(f'<div class="lab-grid" lang="{locale()}">{"".join(cards)}</div>')
    st.header(t("How each lab works", "Har bir laboratoriya qanday ishlaydi"))
    stages = "".join(f'<li>{escape(tr(section))}</li>' for section in SECTIONS)
    st.html(f'<ol class="study-path" lang="{locale()}">{stages}</ol>')
