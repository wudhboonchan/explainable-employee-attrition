export default function renderDashboard({ parentElement }) {
  const root = parentElement.querySelector("#medco-review");
  const nav = [...root.querySelectorAll("[data-screen]")];
  const panels = [...root.querySelectorAll("[data-panel]")];
  const buttons = [...root.querySelectorAll("[data-case]")];
  const detail = root.querySelector("#medco-v2-case");
  const cases = {
    "54": {
      name: "Julia Müller",
      outcome: "The model raised an alert. The employee stayed.",
      forest: "59.69", lime: "34.71",
      factors: [["No overtime", -0.148], ["Monthly income 2,341 (2,948 or less)", 0.056], ["Age 27 (30 or under)", 0.0495], ["1 year at the company (3 or less)", 0.0406], ["Stock option level 1", -0.0374], ["Research and Development", -0.0335], ["1 year of total work experience (6 or less)", 0.0325], ["Job level 1", 0.0319]],
      reading: "The model’s score is above 50%. The simpler explanation’s score is below 50%, so it cannot account for this alert on its own.",
    },
    "959": {
      name: "Lukas Keller",
      outcome: "The model raised an alert. The employee left.",
      forest: "93.17", lime: "59.33",
      factors: [["Worked overtime", 0.1492], ["Monthly income 2,121 (2,948 or less)", 0.0573], ["Age 19 (30 or under)", 0.0519], ["Stock option level 0", 0.0487], ["1 year at the company (3 or less)", 0.0423], ["Sales department", 0.0359], ["Distance from home: 21 (unit unspecified)", 0.035], ["Single", 0.0335]],
      reading: "Both scores are above 50%. The simpler explanation’s score is 33.84 points lower, so it only partly explains the model’s high score.",
    },
    "1804": {
      name: "Michael Huber",
      outcome: "The model did not raise an alert. The employee stayed.",
      forest: "3.85", lime: "11.49",
      factors: [["No overtime", -0.1479], ["Stock option level 1", -0.0385], ["Research and Development", -0.0364], ["Job satisfaction level 4", -0.0266], ["Distance from home: 2 (unit unspecified)", -0.0262], ["Job level 2", -0.021], ["Monthly income 5,762 (between 5,004.50 and 8,420.50)", -0.0197], ["No business travel", -0.0177]],
      reading: "Both scores are below 50%. In the simpler explanation, no overtime is the strongest factor pointing toward staying.",
    },
  };
  let screen = "workforce";
  let caseId = "959";
  const signed = weight => (weight < 0 ? "−" : "+") + Math.abs(weight).toFixed(4);
  function renderScreen() {
    panels.forEach(panel => { panel.hidden = panel.dataset.panel !== screen; });
    nav.forEach(button => {
      if (button.dataset.screen === screen) button.setAttribute("aria-current", "page");
      else button.removeAttribute("aria-current");
    });
  }
  function directionMarkup(label, direction, factors) {
    if (!factors.length) return "";
    const rows = factors.map(([feature, weight]) => `<li><div class="factor-label"><span>${feature}</span><strong class="num">${signed(weight)}</strong></div><div class="track" aria-hidden="true"><i style="--bar:${Math.abs(weight) / 0.16 * 100}"></i></div></li>`).join("");
    return `<section class="${direction}"><h3>${label}</h3><ul>${rows}</ul></section>`;
  }
  function renderCase() {
    const item = cases[caseId];
    buttons.forEach(button => button.setAttribute("aria-pressed", String(button.dataset.case === caseId)));
    const towardLeft = directionMarkup("Points toward leaving", "toward-left", item.factors.filter(([,weight])=>weight>0));
    const towardStay = directionMarkup("Points toward staying", "toward-stay", item.factors.filter(([,weight])=>weight<0));
    detail.innerHTML = `
      <div class="dash-card case-top"><div class="case-header"><h3>Employee ${caseId} | ${item.name}</h3><p class="small muted">${item.outcome}</p></div>
      <section class="case-score" aria-label="Scores for leaving">
      <div class="scores">
        <div><span>Model’s score for leaving</span><strong class="num">${item.forest}%</strong></div>
        <div><span>Simpler explanation’s score</span><strong class="num">${item.lime}%</strong></div>
      </div>
      <div class="score-line" aria-hidden="true"><i class="cutoff"></i><i class="dot" style="left:${item.forest}%"></i><i class="dot diamond" style="left:${item.lime}%"></i></div>
      <div class="score-labels"><span>0%</span><span>Alert starts at 50%</span><span>100%</span></div>
      </section>
      <p class="case-reading">${item.reading}</p>
      </div>
      <div class="dash-card factor-card">
      <div class="factor-intro"><h3>All eight factors in the simpler explanation</h3><p class="small muted">Longer bars show a stronger influence on this employee’s estimated score. Positive weights point toward leaving. Negative weights point toward staying.</p></div>
      <div class="directions">${towardLeft}${towardStay}</div>
      </div>`;
  }
  nav.forEach(button => button.addEventListener("click", () => {
    screen = button.dataset.screen;
    renderScreen();
  }));
  buttons.forEach(button => button.addEventListener("click", () => {
    caseId = button.dataset.case;
    renderCase();
  }));
  renderScreen();
  renderCase();
}
