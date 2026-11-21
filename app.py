from math import ceil
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st
from matplotlib.font_manager import get_font_names
from matplotlib.ticker import PercentFormatter

DATA_PATH = Path(__file__).with_name("WA_Fn-UseC_-HR-Employee-Attrition.csv")
ORANGE = "#FD8900"
GREY = "#8A8A8C"
TEXT_COLOR = "#000000"

st.set_page_config(page_title="Passau MedCo | Workforce Overview", layout="wide")

raw = pd.read_csv(DATA_PATH, encoding="utf-8-sig")
left = raw["Attrition"].eq("Yes")
overtime = raw["OverTime"].eq("Yes")
tenure_band = pd.cut(
    raw["YearsAtCompany"],
    bins=[-1, 1, 4, 9, float("inf")],
    labels=["0–1", "2–4", "5–9", "10+"],
)

st.title("Passau MedCo")
st.caption("AIBIS Exercise 2 · Synthetic employee data")
overview_tab, analysis_tab, performance_tab, explanations_tab = st.tabs(
    ["Workforce Overview", "Attrition Analysis", "Model Performance", "Model Explanations"]
)

cards = [
    ("Employees in the dataset", f"{len(raw):,}", f"{raw['Department'].nunique()} departments"),
    ("Employees who left", f"{left.mean():.1%}", f"{left.sum():,} of {len(raw):,} employees"),
    ("Employees who worked overtime", f"{overtime.mean():.1%}",
     f"{overtime.sum():,} of {len(raw):,} employees"),
    ("Median time at company", f"{raw['YearsAtCompany'].median():g} years",
     "Middle value across all employees"),
]
card_html = "".join(
    f'<div class="workforce-item"><p>{label}</p><strong>{value}</strong>'
    f'<span>{detail}</span>'
    + (
        f'<div class="workforce-track" aria-hidden="true">'
        f'<i style="width:{fraction:.1%}"></i></div>'
        if fraction is not None else ""
    )
    + "</div>"
    for (label, value, detail), fraction in zip(
        cards, [None, left.mean(), overtime.mean(), None]
    )
)
with overview_tab:
    st.markdown(
        f"""
        <style>
          .stApp, .stApp h1, .stApp h3, .stApp p, .workforce-item {{
            font-family: "Avenir Next", "Segoe UI", Arial, sans-serif;
          }}
          .stApp [data-testid="stCaptionContainer"],
          .stApp [data-testid="stCaptionContainer"] *,
          .stApp [data-baseweb="tab"] {{
            color: {TEXT_COLOR};
            opacity: 1;
          }}
          .stApp h1 {{ font-weight: 650; letter-spacing: -.035em; }}
          .stMainBlockContainer {{ max-width: 90rem; }}
          .stApp h3 {{ font-weight: 600; letter-spacing: -.015em; }}
          .workforce-metrics {{
            display: grid;
            grid-template-columns: repeat(4, minmax(0, 1fr));
            gap: .75rem;
            margin: .6rem 0 1.1rem;
          }}
          .workforce-item {{
            display: grid;
            align-content: start;
            gap: .35rem;
            padding: 1.05rem 1.15rem;
            background: #f5f5f4;
            border: 1px solid #eeedeb;
            border-radius: 20px;
            color: {TEXT_COLOR};
          }}
          .workforce-item p {{ margin: 0; font-size: .88rem; font-weight: 550; min-height: 2.6em; }}
          .workforce-track {{ height: 5px; margin-top: .4rem; border-radius: 4px; background: #e5e3df; overflow: hidden; }}
          .workforce-track i {{ display: block; height: 100%; border-radius: inherit; background: {ORANGE}; }}
          .stApp [data-testid="stVerticalBlockBorderWrapper"] {{ border-radius: 20px; }}
          .workforce-item strong {{ font-size: 1.9rem; line-height: 1.15; font-weight: 650; font-variant-numeric: tabular-nums; }}
          .workforce-item span {{ font-size: .8rem; color: {TEXT_COLOR}; }}
          @media (max-width: 900px) {{
            .workforce-metrics {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }}
          }}
          @media (max-width: 480px) {{
            .workforce-metrics {{ grid-template-columns: 1fr; }}
            .workforce-item p {{ min-height: 0; }}
          }}
        </style>
        <section class="workforce-metrics" aria-label="Workforce metrics">{card_html}</section>
        """,
        unsafe_allow_html=True,
    )

overtime_summary = left.groupby(overtime).agg(employees="size", departed="sum", rate="mean")
tenure_summary = left.groupby(tenure_band, observed=True).agg(
    employees="size", departed="sum", rate="mean"
)
peak_rate = max(overtime_summary["rate"].max(), tenure_summary["rate"].max())
chart_limit = min(1, ceil(peak_rate * 13) / 10)


chart_font = next(
    (name for name in ("Avenir Next", "Segoe UI", "Arial")
     if name in get_font_names()),
    "DejaVu Sans",
)


def show_departures(summary, labels, colors, axis_label):
    fig, ax = plt.subplots(figsize=(5.2, 3), layout="constrained")
    bars = ax.bar(labels, summary["rate"], color=colors, width=0.62)
    annotations = ax.bar_label(
        bars,
        labels=[
            f"{row.rate:.1%}\n({row.departed:,}/{row.employees:,})"
            for row in summary.itertuples()
        ],
        padding=4,
        color=TEXT_COLOR,
    )
    ax.set(xlabel=axis_label, ylabel="% of employees who left",
           ylim=(0, chart_limit))
    ax.set_yticks([step / 10 for step in range(round(chart_limit * 10) + 1)])
    ax.yaxis.set_major_formatter(PercentFormatter(1, decimals=0))
    ax.spines[["top", "right"]].set_visible(False)
    ax.tick_params(colors=TEXT_COLOR)
    ax.set_axisbelow(True)
    ax.grid(axis="y", color="#e6e6e6")
    for label in [ax.xaxis.label, ax.yaxis.label, *ax.get_xticklabels(),
                  *ax.get_yticklabels(), *annotations]:
        label.set_fontfamily(chart_font)
        label.set_color(TEXT_COLOR)
    st.pyplot(fig)
    plt.close(fig)


departments = left.groupby(raw["Department"]).agg(
    employees="size", departed="sum", rate="mean"
).sort_values("employees")
departments["stayed"] = departments["employees"] - departments["departed"]
department_bar_height = 0.6
department_labels = departments.index.map({"Research & Development": "R&D", "Sales": "Sales", "Human Resources": "HR"})
role_overtime = (
    left.groupby([raw["JobRole"], overtime])
    .agg(departed="sum", employees="size", rate="mean")
    .unstack()
    .dropna()
)
role_gap = role_overtime["rate"][True] - role_overtime["rate"][False]

with overview_tab:
    counts_panel, rates_panel = st.columns(2)
    with counts_panel, st.container(border=True):
        st.subheader("Employees by department")
        fig, ax = plt.subplots(figsize=(5.2, 3), layout="constrained")
        ax.barh(department_labels, departments["stayed"], color=GREY, label="Stayed",
                height=department_bar_height)
        ax.barh(
            department_labels, departments["departed"], left=departments["stayed"],
            color=ORANGE, label="Left", height=department_bar_height,
        )
        for y, row in enumerate(departments.itertuples()):
            ax.annotate(
                f"{row.departed:,} left / {row.employees:,} total",
                (row.employees, y), xytext=(5, 0), textcoords="offset points",
                va="center", fontsize=9, color=TEXT_COLOR, fontfamily=chart_font,
            )
        ax.set(xlabel="Number of employees", xlim=(0, departments["employees"].max() * 1.55))
        ax.spines[["top", "right"]].set_visible(False)
        ax.legend(loc="lower right", frameon=False)
        for label in [ax.xaxis.label, *ax.get_xticklabels(), *ax.get_yticklabels()]:
            label.set_fontfamily(chart_font)
            label.set_color(TEXT_COLOR)
        st.pyplot(fig)
        plt.close(fig)
        st.caption("R&D = Research & Development. HR = Human Resources.")

    with rates_panel, st.container(border=True):
        st.subheader("Percentage who left by department")
        fig, ax = plt.subplots(figsize=(5.2, 3), layout="constrained")
        bars = ax.barh(department_labels, departments["rate"], color=ORANGE,
                       height=department_bar_height)
        ax.bar_label(
            bars, labels=[f"{rate:.1%}" for rate in departments["rate"]],
            padding=5, color=TEXT_COLOR, fontfamily=chart_font,
        )
        ax.set(xlabel="% of employees who left", xlim=(0, departments["rate"].max() * 1.25))
        ax.xaxis.set_major_formatter(PercentFormatter(1, decimals=0))
        ax.spines[["top", "right"]].set_visible(False)
        for label in [ax.xaxis.label, *ax.get_xticklabels(), *ax.get_yticklabels()]:
            label.set_fontfamily(chart_font)
            label.set_color(TEXT_COLOR)
        st.pyplot(fig)
        plt.close(fig)
        st.caption(
            "Sales had the highest percentage who left. "
            "R&D recorded the most departures and had the largest workforce."
        )

with analysis_tab:
    overtime_panel, tenure_panel = st.columns(2)
    with overtime_panel, st.container(border=True):
        st.subheader("Departures by overtime status")
        show_departures(
            overtime_summary, ["No overtime", "Worked overtime"],
            [GREY, ORANGE], "Overtime status",
        )
        st.caption(
            f"In {(role_gap > 0).sum()} of {len(role_gap)} job roles, "
            "a higher percentage of employees who worked overtime left. "
            "The data shows an association. Reasons for leaving are unknown."
        )
    with tenure_panel, st.container(border=True):
        st.subheader("Departures by company tenure")
        show_departures(
            tenure_summary, tenure_summary.index, ORANGE, "Recorded years at company",
        )
        st.caption("The 0–1 year group had the highest observed percentage of departures.")

    with st.container(border=True):
        st.subheader("Overtime within each job role")
        comparison = pd.DataFrame(index=role_gap.sort_values(ascending=False).index)
        comparison.index.name = "Job role"
        for worked, label in [(False, "No overtime"), (True, "Worked overtime")]:
            comparison[label] = [
                f"{role_overtime['rate'].at[role, worked]:.1%} "
                f"({role_overtime['departed'].at[role, worked]:,}/"
                f"{role_overtime['employees'].at[role, worked]:,})"
                for role in comparison.index
            ]
        st.dataframe(comparison)
        st.caption("Compare the percentages within each row. Small groups can vary more.")

with overview_tab:
    st.caption(
        "Percentages describe the supplied records. "
        "An annual turnover rate would require a defined observation period."
    )

with performance_tab:
    st.subheader("Model performance on the test set")
    st.info(
        "Evaluation results are pending. This section will show correctly flagged departures, "
        "missed departures, false alerts, and correctly predicted stays."
    )

with explanations_tab:
    st.subheader("Individual predictions with LIME")
    st.selectbox(
        "Employee case",
        ["Clear departure prediction", "Clear stay prediction", "Near the decision threshold"],
        help="The three example cases will be available after the model is evaluated.",
    )
    st.info("The actual outcome, model prediction, and LIME explanation are pending.")

    st.subheader("Global feature importance")
    st.info("Permutation feature importance results from the test set are pending.")
