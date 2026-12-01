from io import BytesIO
import json
from math import ceil
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

from lime_display import style_lime_html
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
def show_explanation_table(table, *, formatters=None):
    """Render all rows and allow headers and long explanations to wrap."""
    st.markdown(
        """
<style>
.explanation-table table { width: 100%; margin: 0; }
.explanation-table th, .explanation-table td {
    font-size: 0.875rem;
    white-space: normal;
    overflow-wrap: anywhere;
    text-align: left;
    vertical-align: top;
}
</style>
"""
        + '<div class="explanation-table">'
        + table.to_html(index=False, escape=True, border=0, formatters=formatters)
        + '</div>',
        unsafe_allow_html=True,
    )


def show_metric_cards(cards, fractions, section_label, diagrams=None):
    if diagrams is None:
        diagrams = [""] * len(cards)
    card_html = "".join(
        f'<div class="workforce-item"><p>{label}</p><strong>{value}</strong>'
        f'<span>{detail}</span>'
        + (
            f'<div class="workforce-track" aria-hidden="true">'
            f'<i style="width:{fraction:.1%}"></i></div>'
            if fraction is not None else ""
        )
        + diagram
        + "</div>"
        for (label, value, detail), fraction, diagram in zip(cards, fractions, diagrams)
    )
    st.markdown(
        f'<section class="workforce-metrics metrics-{len(cards)}" '
        f'aria-label="{section_label}">{card_html}</section>',
        unsafe_allow_html=True,
    )


st.markdown(
    f"""
    <style>
      .stApp, .stApp h1, .stApp h3, .stApp p, .workforce-item {{
        font-family: "Avenir Next", "Segoe UI", Arial, sans-serif;
      }}
      .stApp [data-testid="stCaptionContainer"],
      .stApp [data-testid="stCaptionContainer"] *,
      .stApp [data-baseweb="tab"] {{
        color: var(--text-color, inherit);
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
      .workforce-metrics.metrics-3 {{ grid-template-columns: repeat(3, minmax(0, 1fr)); }}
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
      .metric-matrix {{
        display: grid;
        grid-template-columns: repeat(2, 2.7rem);
        gap: .25rem;
        margin-top: .45rem;
      }}
      .metric-matrix span {{
        background: #e5e3df;
        text-align: center;
        border-radius: .35rem;
        padding: .2rem;
        font-variant-numeric: tabular-nums;
      }}
      .metric-matrix .metric-counted {{ background: #ffe1bd; }}
      .metric-matrix .metric-correct {{ background: {ORANGE}; font-weight: 700; }}
      @media (max-width: 900px) {{
        .workforce-metrics, .workforce-metrics.metrics-3 {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }}
      }}
      @media (max-width: 480px) {{
        .workforce-metrics, .workforce-metrics.metrics-3 {{ grid-template-columns: 1fr; }}
        .workforce-item p {{ min-height: 0; }}
      }}
    </style>
    """,
    unsafe_allow_html=True,
)

with overview_tab:
    show_metric_cards(cards, [None, left.mean(), overtime.mean(), None], "Workforce metrics")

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


def show_percent_who_left(summary, labels, colors, axis_label):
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
            "R&D had the most employees leave and had the largest workforce."
        )

with analysis_tab:
    overtime_panel, tenure_panel = st.columns(2)
    with overtime_panel, st.container(border=True):
        st.subheader("Employees who left by overtime status")
        show_percent_who_left(
            overtime_summary, ["No overtime", "Worked overtime"],
            [GREY, ORANGE], "Overtime status",
        )
        st.caption(
            f"In {(role_gap > 0).sum()} of {len(role_gap)} job roles, "
            "a higher percentage of employees who worked overtime left. "
            "The data shows an association. Reasons for leaving are unknown."
        )
    with tenure_panel, st.container(border=True):
        st.subheader("Employees who left by company tenure")
        show_percent_who_left(
            tenure_summary, tenure_summary.index, ORANGE, "Recorded years at company",
        )
        st.caption("The 0–1 year group had the highest percentage of employees who left.")

    with st.container(border=True):
        st.subheader("Overtime within each job role")
        roles = role_gap.sort_values(ascending=False).index
        positions = range(len(roles))
        fig, ax = plt.subplots(figsize=(9, 5.4), layout="constrained")
        for worked, label, offset, color in [
            (False, "No overtime", -0.18, GREY),
            (True, "Worked overtime", 0.18, ORANGE),
        ]:
            rates = role_overtime["rate"].loc[roles, worked]
            left_counts = role_overtime["departed"].loc[roles, worked]
            counts = role_overtime["employees"].loc[roles, worked]
            bars = ax.barh([y + offset for y in positions], rates, height=0.30,
                           color=color, label=label)
            ax.bar_label(
                bars, labels=[f"{rate:.1%} ({n}/{total})"
                              for rate, n, total in zip(rates, left_counts, counts)],
                padding=5, color=TEXT_COLOR, fontfamily=chart_font, fontsize=9,
            )
        ax.set_yticks(positions, roles)
        ax.invert_yaxis()
        ax.set(xlabel="% of employees who left",
               xlim=(0, min(1.2, role_overtime["rate"].max().max() + 0.16)))
        ax.xaxis.set_major_formatter(PercentFormatter(1, decimals=0))
        ax.spines[["top", "right"]].set_visible(False)
        ax.legend(loc="lower right", frameon=False)
        ax.set_axisbelow(True)
        ax.grid(axis="x", color="#e6e6e6")
        for label in [ax.xaxis.label, *ax.get_xticklabels(), *ax.get_yticklabels()]:
            label.set_fontfamily(chart_font)
            label.set_color(TEXT_COLOR)
        st.pyplot(fig)
        plt.close(fig)
        st.caption("Each label shows the percentage who left and the count behind it (left / total).")

metrics = None
with performance_tab:
    st.subheader("Model performance on the test set")
    metrics_path = Path(__file__).with_name("model_metrics.json")
    if not metrics_path.is_file():
        st.info("Run the evaluation export in the ML notebook to view the results here.")
    else:
        metrics = json.loads(metrics_path.read_text(encoding="utf-8"))
        tn = metrics["true_negative"]
        fp = metrics["false_positive"]
        fn = metrics["false_negative"]
        tp = metrics["true_positive"]
        total = tn + fp + fn + tp
        st.caption(
            f"{metrics['model']} · {metrics['evaluation']} · "
            f"Decision threshold {metrics['threshold']:.2f}"
        )
        accuracy = (tn + tp) / total
        precision = tp / (tp + fp) if tp + fp else None
        recall = tp / (tp + fn) if tp + fn else None
        counts = (tn, fp, fn, tp)
        diagrams = []
        for included, correct in [
            ((0, 1, 2, 3), (0, 3)),
            ((1, 3), (3,)),
            ((2, 3), (3,)),
        ]:
            tiles = []
            for index, count in enumerate(counts):
                style = "metric-correct" if index in correct else (
                    "metric-counted" if index in included else ""
                )
                tiles.append(f'<span class="{style}">{count:,}</span>')
            diagrams.append(
                '<div class="metric-matrix" aria-hidden="true">' + "".join(tiles) + "</div>"
            )
        show_metric_cards(
            [
                ("Accuracy", f"{accuracy:.1%}", f"{tn + tp} of {total} predictions were correct."),
                ("Precision", f"{precision:.1%}" if precision is not None else "Unavailable",
                 f"{tp} of {tp + fp} flagged employees actually left."),
                ("Recall", f"{recall:.1%}" if recall is not None else "Unavailable",
                 f"The model flagged {tp} of the {tp + fn} employees who left."),
            ],
            [None, None, None],
            "Model performance metrics",
            diagrams,
        )

        st.caption("In the mini matrices, orange marks the correct predictions counted in the metric. Orange and light orange together show the group being measured.")

        st.markdown("#### Confusion matrix")
        st.markdown(
            f"""
            <style>
              .stApp table.confusion-matrix {{
                width: 100%;
                max-width: 35rem;
                table-layout: fixed;
                border-collapse: separate;
                border-spacing: .4rem;
                margin: 0 0 .7rem;
                font-family: "Avenir Next", "Segoe UI", Arial, sans-serif;
              }}
              .stApp .confusion-matrix th,
              .stApp .confusion-matrix td {{
                text-align: center;
                vertical-align: middle;
                padding: .6rem .35rem;
                border: 0;
                overflow-wrap: anywhere;
              }}
              .stApp .confusion-matrix th {{ font-size: .85rem; }}
              .stApp .confusion-matrix td {{
                background: #f5f5f4;
                color: #000;
                border: 1px solid #eeedeb;
                border-radius: 12px;
              }}
              .stApp .confusion-matrix td.matrix-error {{
                background: #fff0df;
                border-color: #f3c896;
              }}
              .confusion-matrix strong {{
                display: block;
                font-size: clamp(1.6rem, 4vw, 2.2rem);
                line-height: 1.15;
                font-variant-numeric: tabular-nums;
              }}
              .confusion-matrix span {{ font-size: .8rem; }}
            </style>
            <table class="confusion-matrix" aria-label="Confusion matrix">
            <thead><tr><th scope="col">Actual outcome</th><th scope="col">Predicted stayed</th><th scope="col">Predicted left</th></tr></thead>
            <tbody>
            <tr><th scope="row">Actually stayed</th><td><strong>{tn:,}</strong><span>Correctly predicted stays</span></td><td class="matrix-error"><strong>{fp:,}</strong><span>False alerts</span></td></tr>
            <tr><th scope="row">Actually left</th><td class="matrix-error"><strong>{fn:,}</strong><span>Missed cases</span></td><td><strong>{tp:,}</strong><span>Correctly flagged</span></td></tr>
            </tbody></table>
            """,
            unsafe_allow_html=True,
        )
        st.caption(
            f"Test average precision was {metrics['average_precision']:.3f}. "
            "It measures how well the forest ranks employees who left across decision cutoffs."
        )
        st.caption("These results are from synthetic data and do not support individual HR decisions.")

with explanations_tab:
    st.subheader("Individual predictions with LIME")
    results_path = Path(__file__).with_name("xai_results.json")
    xai = json.loads(results_path.read_text(encoding="utf-8")) if results_path.is_file() else None
    if xai is None:
        st.info("Run the export cell in the XAI notebook to view the explanations here.")
    elif (
        not metrics
        or not xai.get("model_bundle_sha256")
        or xai["model_bundle_sha256"] != metrics.get("model_bundle_sha256")
    ):
        st.info("Run the ML notebook, then the XAI notebook, to show matching model results.")
    else:
        st.caption(f"{xai['model']} · Test-set examples")
        cases = xai["cases"]
        st.markdown(
            """<style>
            .st-key-lime_case_buttons button {
                border: 1px solid #FD8900;
                border-radius: 8px;
                min-height: 46px;
                padding: .65rem 1rem;
                color: #000;
                background: #fff;
                white-space: normal;
            }
            .st-key-lime_case_buttons button[kind="primary"],
            .st-key-lime_case_buttons button[data-testid="stBaseButton-primary"] {
                background: #9B4300;
                border-color: #9B4300;
                color: #fff;
                font-weight: 650;
            }
            .st-key-lime_case_buttons button[kind="primary"] p,
            .st-key-lime_case_buttons button[data-testid="stBaseButton-primary"] p {
                color: #fff;
            }
            </style>""",
            unsafe_allow_html=True,
        )
        def select_case(name):
            st.session_state.lime_case = name

        title = st.session_state.get("lime_case")
        if title not in cases:
            title = next(iter(cases))

        with st.container(key="lime_case_buttons"):
            st.write("Employee case")
            for column, name in zip(st.columns(len(cases)), cases):
                column.button(
                    name,
                    key=f"lime-case-{name}",
                    type="primary" if name == title else "secondary",
                    on_click=select_case,
                    args=(name,),
                    use_container_width=True,
                )
        case = cases[title]
        reliability = case["reliability"]
        st.caption(f"Employee {case['employee_id']}")
        show_metric_cards(
            [
                ("Actual outcome", case["actual"], "Recorded in the test set"),
                ("Model prediction", case["prediction"],
                 f"Decision threshold {xai['threshold']:.2%}"),
                ("Forest score for Left", f"{case['left_score']:.2%}",
                 "Score used to make the prediction"),
            ],
            [None, None, None],
            "Selected employee case",
        )
        st.write(
            f"**LIME approximation at this record:** {reliability['local_score']:.2%} · "
            f"**Gap from the forest:** {reliability['absolute_score_gap'] * 100:.1f} percentage points · "
            f"**Local fit (weighted R²):** {reliability['local_fit']:.2f}"
        )
        approximation_flags_left = reliability["local_score"] >= xai["threshold"]
        if approximation_flags_left != (case["prediction"] == "Left"):
            st.caption("The LIME approximation falls on the opposite side of the cutoff from the forest's score.")
        image_path = results_path.parent / "slide-assets" / case["image"]
        html_path = image_path.with_suffix(".html")
        if html_path.is_file():
            html = html_path.read_text(encoding="utf-8")
            max_weight = max(
                abs(row["LIME weight"])
                for example in cases.values()
                for row in example["weights"]
            )
            html = style_lime_html(html, max_weight)
            # Streamlit renders inactive tabs too. Start LIME's JavaScript only when visible.
            chart_document = json.dumps(html).replace("<", r"\u003c")
            components.html(
                f"""<style>body {{ margin: 0; }} iframe {{ width: 100%; height: 445px; border: 0; }}</style>
                <iframe id="lime-chart" title="LIME explanation"></iframe>
                <script>
                    const chart = document.getElementById("lime-chart");
                    const observer = new IntersectionObserver(([entry]) => {{
                        if (entry.isIntersecting) {{
                            chart.srcdoc = {chart_document};
                            observer.disconnect();
                        }}
                    }});
                    observer.observe(chart);
                </script>""",
                height=445,
            )
        elif image_path.is_file():
            st.image(str(image_path))
        else:
            st.info("The LIME chart is unavailable. The table below lists its weights.")
        st.write(case["interpretation"])
        with st.expander("View exact LIME weights"):
            st.dataframe(
                pd.DataFrame(case["weights"]),
                width=620,
                use_container_width=False,
                hide_index=True,
                column_config={
                    "Condition": st.column_config.TextColumn("Feature condition", width="large"),
                    "LIME weight": st.column_config.NumberColumn("LIME weight", format="%+.4f"),
                },
            )
            st.caption("Positive weights raise LIME's local score for Left. Negative weights lower it.")
        with st.expander("How reliable is this explanation?"):
            runs = reliability["runs"]
            same_top3 = reliability["runs_with_same_top3"]
            top_three = (
                f"The original top three all appeared somewhere in the list in each of the {runs} runs."
                if reliability["top3_in_every_run"]
                else "Some of the original top three dropped out of the list in repeated runs."
            )
            st.markdown(
                f"- **Stability:** {same_top3} of {runs} runs had the same three strongest "
                f"conditions, regardless of order. {top_three}\n"
                f"- **Local fit:** Weighted R² ranged from {reliability['local_fit_min']:.2f} "
                f"to {reliability['local_fit_max']:.2f} across those runs. It measures fit on "
                "the generated records used to train the LIME approximation.\n"
                "- **Score gap:** The gap above compares LIME with Random Forest on this "
                "employee's actual record. A large gap limits what the chart can tell us "
                "about the forest's decision."
            )

        st.subheader("Global feature importance")
        st.caption(
            "Permutation feature importance on the test set. "
            f"Average Precision before shuffling: {xai['test_average_precision']:.3f}."
        )
        top = pd.DataFrame(xai["top_features"]).iloc[::-1]
        fig, ax = plt.subplots(figsize=(7, 4), layout="constrained")
        ax.barh(
            top["Field"], top["Mean drop in average precision"],
            xerr=top["Standard deviation"], color=ORANGE, ecolor=TEXT_COLOR, capsize=3,
        )
        ax.axvline(0, color=TEXT_COLOR, linewidth=1)
        ax.set_xlabel("Average Precision lost after shuffling the field")
        ax.spines[["top", "right"]].set_visible(False)
        for label in [ax.xaxis.label, *ax.get_xticklabels(), *ax.get_yticklabels()]:
            label.set_fontfamily(chart_font)
            label.set_color(TEXT_COLOR)
        with BytesIO() as chart:
            fig.savefig(chart, format="png", dpi=160, facecolor="white")
            st.image(chart.getvalue(), width=640)
        plt.close(fig)
        st.caption(
            "Longer bars show fields the model relied on more. "
            "Whiskers show how much the result varied across 30 shuffles."
        )

        sp_lime = xai.get("sp_lime")
        if sp_lime:
            st.subheader("Cross-check with SP-LIME")
            st.caption(
                f"LIME explanations for all {sp_lime['employees_explained']} test employees, "
                "added up per field (square root of the summed absolute weights)."
            )
            lime_top = pd.DataFrame(sp_lime["top_features"])
            pfi_leader = xai["top_features"][0]["Field"]
            fig, ax = plt.subplots(figsize=(7, 4), layout="constrained")
            ordered = lime_top.iloc[::-1]
            ax.barh(
                ordered["Field"], ordered["Aggregated LIME importance"],
                color=[ORANGE if field == pfi_leader else GREY for field in ordered["Field"]],
            )
            ax.set_xlabel("Aggregated LIME importance")
            ax.spines[["top", "right"]].set_visible(False)
            for label in [ax.xaxis.label, *ax.get_xticklabels(), *ax.get_yticklabels()]:
                label.set_fontfamily(chart_font)
                label.set_color(TEXT_COLOR)
            with BytesIO() as chart:
                fig.savefig(chart, format="png", dpi=160, facecolor="white")
                st.image(chart.getvalue(), width=640)
            plt.close(fig)

            agreement = (
                f"Both methods rank **{pfi_leader}** first. "
                if lime_top.iloc[0]["Field"] == pfi_leader
                else f"Aggregated LIME ranks **{lime_top.iloc[0]['Field']}** first, while "
                f"permutation importance ranks **{pfi_leader}** first. "
            )
            st.write(
                agreement
                + f"Across all fields, the two rankings have a rank correlation of "
                f"{sp_lime['rank_correlation_with_pfi']:.2f} (1.00 would be identical). "
                "Aggregated LIME shows how strongly a field moves the score for generated "
                "neighbours. Permutation importance shows how much the ranking of real test "
                "employees worsens when the field is shuffled."
            )
            with st.expander("Compare the rankings"):
                ranking = lime_top.rename(columns={"Share of explanations showing it": "Shown in explanations"})
                show_explanation_table(
                    ranking[["Field", "LIME rank", "PFI rank", "Aggregated LIME importance", "Shown in explanations"]],
                    formatters={
                        "Aggregated LIME importance": "{:.3f}".format,
                        "Shown in explanations": "{:.1%}".format,
                    },
                )
            with st.expander("Representative employees picked by SP-LIME"):
                show_explanation_table(pd.DataFrame(sp_lime["picked_employees"]))
                st.caption(
                    f"Together, these five explanations cover {sp_lime['coverage']:.0%} of the "
                    "total condition importance. SP-LIME picks for coverage of conditions, not for "
                    f"balanced outcomes. Median local fit across all test employees: "
                    f"{sp_lime['median_local_fit']:.2f}."
                )

st.markdown(
    """
    <style>
      @import url("https://fonts.googleapis.com/css2?family=JetBrains+Mono&display=swap");
      .project-footer {
        border-top: 1px solid #dedede;
        margin-top: 2rem;
        padding: 1rem 0;
        font-family: "JetBrains Mono", monospace;
        font-size: .85rem;
        text-align: center;
        color: var(--text-color, #000);
      }
    </style>
    <footer class="project-footer" aria-label="Project information">
      Group 2: Two Steps Ahead · AI-Based Business Information Systems · University of Passau
    </footer>
    """,
    unsafe_allow_html=True,
)
