from math import ceil


def style_lime_html(html, max_weight):
    """Apply the project's presentation styling to native LIME HTML."""
    lime_style = """
        <style>
          * { scrollbar-width: none; }
          .lime, .lime svg text, .lime table {
            font-family: "Avenir Next", "Segoe UI", Arial, sans-serif !important;
          }
          .lime.explanation { width: 480px !important; max-width: 100%; }
          *::-webkit-scrollbar { display: none; }
        </style>
    """
    html = html.replace("</head>", lime_style + "</head>", 1)
    # Increase native explanation bar height; LIME recalculates row spacing.
    html = html.replace(
        "new _bar_chart2.default(svg, exp, true, names, colors, true, 10)",
        "new _bar_chart2.default(svg, exp, true, names, colors, true, 18)",
        1,
    )
    # Use one scale for every case so bar lengths remain comparable.
    weight_limit = max(0.05, ceil(max_weight * 20) / 20)
    html = html.replace("Math.max(1, max_weight)", f"{weight_limit:g}", 1)
    html = html.replace("var space_between_bars = 0;", "var space_between_bars = 7;", 1)
    return html
