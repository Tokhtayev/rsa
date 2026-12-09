"""Crypto-Lab's Streamlit entry point."""

from functools import partial

import streamlit as st

from crypto_lab.content import LESSONS
from crypto_lab.simulators import LABS
from crypto_lab.ui import ROUTES, dashboard, lesson_page, setup, shell, t, tr

setup()
pages = {"home": st.Page(dashboard, title=t("Overview", "Umumiy ko‘rinish"), default=True)}
for slug, lesson in LESSONS.items():
    simulator, visual = LABS[slug]
    pages[slug] = st.Page(partial(lesson_page, slug, simulator, visual),
                          title=tr(lesson.title), url_path=ROUTES[slug])

page = st.navigation(list(pages.values()), position="hidden")
shell(pages)
page.run()
