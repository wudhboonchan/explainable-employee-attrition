from pathlib import Path

import streamlit as st

st.set_page_config(page_title="Passau MedCo", layout="wide")

st.html("""
<style>
[data-testid="stMainBlockContainer"] {
    max-width: none;
    padding: 3rem 0 0;
}
</style>
""")
directory = Path(__file__).parent
render_dashboard = st.components.v2.component(
    "medco_dashboard",
    html=(directory / "dashboard.html").read_text(encoding="utf-8"),
    js=(directory / "dashboard.js").read_text(encoding="utf-8"),
    isolate_styles=False,
)
render_dashboard(key="passau_medco")
