# Team Briefing Exercise 2 (Group 2, LIME)

As of 26 Nov 2026 · German version: [Team_Briefing_DE.md](Team_Briefing_DE.md)

**Reading time:** about 30 minutes to read. Plan about 60 minutes if you also click through the website and quiz yourself with the questions in Part 9.

**Fastest route if you are short on time:** Part 1 → Part 8 (guiding questions) → Part 9 (tutor questions).

---

## Part 1: What is this about?

**The story:** A fictional company (Passau MedCo) is losing too many people. The CEO wants to know **who** leaves, **why**, and whether it can be **predicted**.

**The assignment has three steps:**

1. **Look at the data (EDA):** What does the workforce look like, and where do especially many people leave?
2. **Build a prediction program (ML):** A computer learns from past cases and says for each person: "likely to leave" or "likely to stay".
3. **Make the program explainable (XAI):** The computer should not just say "leaves" but also **why**. We use **LIME** for this.

The result is a **15-minute presentation** for managers (±10%): about 10 minutes of slides and 5 minutes of live demo.

**Dates:**
- Submit the PDF using the chair's template: **Tue, 8 Dec 2026, 23:59**, via Stud.IP. Late submissions get 0 points.
- Presentation: **Thu, 10 Dec 2026, 12:00–14:00 block**. In slot 6 we are the discussant for Group 4. In slot 8 we present, and Group 4 is our discussant.

---

## Part 2: What is in the repo?

| File | What it is, in plain words |
|---|---|
| `WA_Fn-UseC_-HR-Employee-Attrition.csv` | The raw data: a table of 1,470 employees and 35 columns (age, income, overtime, left yes/no …) |
| `Employee_Attrition_EDA.ipynb` | **Step 1:** look at the data, check it and draw charts |
| `Employee_Attrition_ML.ipynb` | **Step 2:** train and test the prediction model |
| `Employee_Attrition_XAI.ipynb` | **Step 3:** explain predictions with LIME, plus a global explanation and reliability checks |
| `app.py` | The **website** (dashboard): https://xai-employee-attrition.streamlit.app/ |
| `model_metrics.json`, `xai_results.json` | Result sheets: the notebooks write numbers into them, the website reads them |
| `xai_model.joblib` | The trained model saved as a file, so the XAI notebook uses exactly the same model |
| `slide-assets/` | Images of the LIME explanations for slides and website |
| `requirements.txt` | Packages for the website. Streamlit Cloud installs exactly these. |
| `requirements-notebooks.txt` | Packages for the notebooks (scikit-learn is pinned to 1.7.2) |

**How the website connects to the repo:** The website computes nothing itself. It only reads the CSV, the JSON files and `slide-assets/` from the `main` branch on GitHub. When a result changes: rerun the notebook → the JSON is rewritten → push to `main` → the website rebuilds automatically.

---

## Part 3: The three notebooks in plain words

### Notebook 1: EDA ("look at the data")

Nothing is predicted here yet, only counted and compared.

**Data quality checks:**
- No missing values and no duplicate employees.
- Three columns are useless because they are the same for everyone: `EmployeeCount` is always 1, `Over18` always "Y", `StandardHours` always 80. `EmployeeNumber` is just an ID. None of these four are used in the analysis.
- There is an **imbalance:** 1,233 stayed but only 237 left (16.1%). This matters for the model later.

**Groups compared** (always "what percentage of the group left"):

| Group | Attrition rate | For comparison |
|---|---|---|
| Worked overtime | **30.5%** (127 of 416) | no overtime: 10.4% (110 of 1,054) |
| Frequent travellers | **24.9%** (69 of 277) | no travel: 8.0% (12 of 150) |
| Sales Representatives | **39.8%** (33 of 83) | everyone: 16.1% |
| First year (0–1 years at company) | **34.9%** (75 of 215) | 10+ years: 10.4% (38 of 366) |
| Sales department | 20.6% (92 of 446) | R&D: 13.8% (133 of 961), HR: 19.0% (12 of 63) |

**Further observations:**
- People who left were younger on average (median 32 vs 36 years) and had been at the company for less time (3 vs 6 years).
- Income is lower among those who left (median 3,202 vs 5,204). But income is strongly linked to work experience (correlation 0.77) and job level (0.92). So it is not automatically a "pay problem".
- Overtime goes with more attrition in 8 of 9 job roles, so the effect is not just a job-role effect. Among Laboratory Technicians, it is 50.0% with overtime vs 15.7% without.
- Overtime also goes with more attrition at every work-life balance rating.

### Notebook 2: ML ("prediction program")

**How does the model (Logistic Regression) work?** Think of a **points system**:
- "Works overtime" adds points towards "leaves".
- "Never travels" subtracts points, i.e. towards "stays".
- All points are added up and converted into a probability between 0% and 100%.
- From **50%** on, the model says "leaves". This is the **threshold**.

The model learns by itself how many points each feature gets, from past cases.

**Splitting the data:**
- **80% (1,176 people) for learning**, **20% (294 people) for testing**. The model never saw the test people. This checks whether it really learned something or just memorised.
- "Stratified" means both parts have the same share of leavers, about 16%.
- **Model selection** used **5-fold cross-validation** on the 1,176 training people. The data is split into 5 parts; five times the model learns on 4 parts and is checked on the fifth. The test people stay untouched.

**Handling the imbalance:** Since only 16% leave, a lazy model could always say "stays" and already be right 84% of the time. That is why we use `class_weight="balanced"`: mistakes on people who left count more during learning. No records are deleted or synthetically created.

**Why Logistic Regression?** Four models were compared fairly:

| Model | Average precision (higher is better) | Actual leavers among the 200 highest scores |
|---|---|---|
| **Logistic Regression** | **0.612** | **111** |
| XGBoost (shallow) | 0.589 | 104 |
| XGBoost (default) | 0.550 | 99 |
| Random Forest | 0.537 | 99 |

Logistic Regression is the simplest option **and** performed best. This matches the lecture (slide 31): with well-structured data, a simple model is not necessarily worse.

**Hyperparameters** are settings chosen before learning:
- `class_weight="balanced"`: leavers count more.
- `max_iter=1000`: the model gets enough steps to finish learning.
- Everything else uses default values. The tutor said this is fine as long as we briefly justify it.

**Result on the 294 test people**, as a confusion matrix:

| | Model says "stays" | Model says "leaves" |
|---|---|---|
| **Actually stayed (247)** | 191 ✅ correct | 56 ❌ false alert |
| **Actually left (47)** | 17 ❌ missed | 30 ✅ caught |

- **Recall 64%:** of 47 people who left, the model finds 30.
- **Precision 35%:** of 86 alerts, 30 are correct, about one in three.
- **Accuracy 75%:** this is **worse** than the lazy "always stays" model at 84%. Our model is still better, because the lazy model finds **zero** leavers. Accuracy is misleading with imbalanced classes.
- **Average precision 0.56:** guessing would give about 0.16 (the share of leavers). The model is a good three times better than chance.

### Notebook 3: XAI ("why does the model say that?")

**LIME, explained with one person:**
1. Take one person.
2. Generate 5,000 slightly changed "imaginary copies" of them: sometimes without overtime, sometimes with a different job role, and so on.
3. Ask the model for each copy: "leaves or stays?"
4. From that, derive a simple rule: "These features pushed this person's score up, these pushed it down."

This is a **local** explanation: it only applies to **this one person**.

**The three selected people** (as the tutor suggested):

| Case | What happened? | Score "leaves" | Main reasons according to LIME |
|---|---|---|---|
| **Clear leaving** (#478) | Left, model says "leaves" ✅ | 99% | Overtime, Sales Representative, little work experience (≤ 6 years) |
| **Clear staying** (#1804) | Stayed, model says "stays" ✅ | 0.3% | No overtime, no business travel, very high job satisfaction |
| **Borderline** (#2068) | Stayed, model says "leaves" ❌ (false alert) | 50.4% | No overtime pulls towards "stays", but the lab technician role and little experience pull towards "leaves". Just above 50%, so an alert. |

The cases were selected by score: the highest, the lowest and the one closest to 50%.

**Permutation feature importance (PFI), the global explanation for the whole model:**
- **Shuffle one column**, for example overtime. Afterwards the values no longer match the people.
- If the model gets much worse, that column was important. Measured with average precision, 30 repetitions per column.
- **Result:** overtime is by far the most important (loss of 0.23). Next are job satisfaction (0.07) and work experience (0.07).

PFI is a **separate method from LIME**. That is exactly what the assignment asks for LIME groups: LIME for the three individual cases plus a separate global method.

---

## Part 4: What was added most recently?

1. **New Section 4 in the XAI notebook:** three checks on whether LIME can be trusted, plus SP-LIME (see Part 5).
2. **Website extended (nothing removed):**
   - an expandable "How reliable is this explanation?" for each LIME case;
   - a new "Cross-check with SP-LIME" section at the bottom.
3. **Requirements split:** `requirements.txt` for the website (kept small), `requirements-notebooks.txt` for the notebooks.
4. **README updated.**

All of this is on a **separate branch** and not yet on `main`. The website only shows the additions once the branch is merged into `main`.

---

## Part 5: What is "How reliable is this explanation?" about?

**The problem:** The lecture warns about this explicitly (slide 44: XAI methods can mislead; slide 45: explanations can create false trust). LIME relies on **randomness**, because the 5,000 imaginary copies are generated randomly. In theory, LIME could say something different next time.

**Analogy:** LIME is like a **witness** describing why the model decided something. Before we show the statement to managers, we check the witness three times:

| Check | Question to the witness | Result |
|---|---|---|
| **1. Stability** | "Do you say the same if I ask you 10 times?" Run LIME 10 times with different randomness. | ✅ The three main reasons came back in all 10 runs. Only the order of nearly equally important reasons sometimes changed (case 1 from rank 3 on). |
| **2. Direction** | "Does your statement match the recording?" Since Logistic Regression is a points system, we can look up the real points. | ✅ All 24 reasons shown point in the same direction as the model's real points. |
| **3. Local fit (R²)** | "How well does your simple rule describe the model?" | ⚠️ Only moderate (0.23–0.34; median across all 294 test people: 0.32). Trust the **direction**, not the exact numbers. |

**SP-LIME** is the same idea at scale: LIME for all 294 test people, then count which reasons appear most often and most strongly overall. SP-LIME also picks 5 people whose explanations together cover as much as possible (72% of the total importance).

**Result:** here too, **overtime is clearly in first place**, just as in PFI. Two different methods reach the same result. The rankings agree strongly overall (rank correlation 0.82, where 1.0 would be identical).

**Why do all this?**
1. **To handle hard tutor questions**, for example "Why use LIME on a model you can read anyway?". Answer: "That is exactly why we could check whether LIME tells the truth, and it does."
2. **A strong slide**: "How reliable are our explanations?" It shows we understood the limits of XAI from the lecture.
3. **Honesty towards management:** we only show what holds up.

**A detail that might come up:** In case 1, "JobLevel = 1" pushes towards "stays". That looks odd, but it is not a LIME error. It comes from the model itself: JobLevel has a coefficient of +0.61, work experience −0.62 and income −0.28. The three features are closely related, and the model splits their joint effect between them. So never interpret JobLevel on its own.

---

## Part 6: What is still open?

**Done:** EDA, model, LIME (3 cases), PFI (global), reliability checks, SP-LIME, dashboard.

**Open until the 8 Dec deadline:**

| Task | Note |
|---|---|
| Review the branch and merge it into `main` | Only then does the website show the additions |
| Split the work in the team | Who builds which slides, who writes the recommendations? |
| Slides in the chair's template (about 10–12) | `2026_AIBIS_Presentation_Template.pptx` from Stud.IP |
| Management recommendations | Draft in Part 8, needs team discussion |
| Timed rehearsal | 15 minutes; 13:30 to 16:30 is allowed |
| Prepare questions for Group 4 | We are their discussant (slot 6) |
| Upload the PDF | File name: `YYYY-MM-DD_Exercise-2_Group-2_GROUPNAME.pdf` |

---

## Part 7: How to explain it to the others (about 5 minutes)

> "We have three notebooks and a website.
>
> **First, the EDA.** The data is clean, nothing is missing. 16% left. What stands out: with overtime, 30% leave instead of 10%. For Sales Reps it is 40%, and in the first year 35%. These are associations, not proven causes.
>
> **Second, the model.** A Logistic Regression, basically a points system. It beat Random Forest and XGBoost in our comparison. We learn on 80% of the data and test on 20%. Because few people leave, we give leavers more weight. Result: the model finds about 2 in 3 people who leave, but only one alert in three is correct. Our verdict: good as an early-warning system for groups, not for decisions about individual people.
>
> **Third, XAI.** LIME explains individual people: a clear 'leaves' case, a clear 'stays' case and a borderline case that was a false alert. Globally we use permutation importance: overtime is by far the most important. We also checked that LIME is stable and agrees with the model. SP-LIME reaches the same result as PFI.
>
> **What is missing:** slides, recommendations and a rehearsal. Let's split that up now."

---

## Part 8: All guiding questions with answers

### EDA (slide 12)
**Main question: "What characteristics describe our workforce, and what trends or patterns arise from the data?"**

**Which variables are interesting and why?**
- **Overtime, business travel, job role, department, tenure:** attrition rates differ most here.
- **Age, income, work experience:** describe the profile of those who left.
- **Left out:** three columns that are the same for everyone, and the employee number, which is just an ID.
- **Watch for duplicate information:** income, job level and work experience are strongly related (job level and income: 0.92). This matches the tutor's redundancy example.

**Which trends and patterns does the data reveal?**
- The workforce is R&D-heavy (65%) and mostly aged 25–44 (72%). 28% work overtime.
- Attrition concentrates among **overtime workers** (30.5% vs 10.4%), **frequent travellers** (24.9%), **Sales Reps** (39.8%) and **first-year employees** (34.9%).
- Leavers are on average younger, shorter-tenured and earn less. But income depends strongly on experience.

### ML (slide 13)
**Main question: "Can we use an ML model to reliably predict employee attrition?"**

**Which algorithm and why?**
- Logistic Regression: it had the best average precision in a fair comparison (0.612 vs 0.537–0.589).
- It is simple, designed for yes/no questions and readable by itself.

**Which parameters and why?**
- `class_weight="balanced"`: leavers count more because they are rare.
- `max_iter=1000`: enough steps to finish learning.
- Everything else is default. The threshold is 50%.

**Which train-test split? Any problems?**
- 80/20, stratified.
- Model selection used 5-fold cross-validation on the 80%. The 20% test data stayed untouched.
- **Problem:** the imbalance (16% vs 84%). Handled by weighting, without deleting data or creating synthetic records.

**How good is the model, and is it suitable?**
- It finds 30 of 47 people who left (64%), with 56 false alerts (precision 35%).
- Average precision 0.56; guessing would give about 0.16.
- **Verdict:** suitable as an **early-warning system** to identify at-risk groups. **Not suitable** for decisions about individual people; there are too many false alerts. The tutor said a weak model is fine as long as we assess it honestly.

### XAI (slide 14)
**Main question: "On which features is the ML model prediction based?"**

**Local: what do the three people tell us?**
- **#478 (leaves, 99%):** overtime, the Sales Rep role and little work experience drive "leaves".
- **#1804 (stays, 0.3%):** no overtime, no travel and high job satisfaction keep the person.
- **#2068 (borderline, 50.4%):** the reasons pull in different directions. "No overtime" speaks for staying, "lab technician and little experience" for leaving. The score landed just above the threshold, and the person stayed: a false alert. This case shows why you should not blindly follow the model in borderline cases.

**Global: which features matter most to the model?**
- **Overtime, by a wide margin.** Then job satisfaction, work experience, number of previous employers and years since last promotion.
- SP-LIME confirms overtime in first place.

**Why can something different matter locally than globally?**
- Globally, overtime matters most. For person #2068, however, the **job role** tipped the balance.
- This matches the tutor's loan example: for a specific person, a feature can dominate even if it is not first on average.

### Managerial recommendations (slide 15)
**Main question: "Can you provide explanations for the root cause alongside recommendations for mitigating the issue in the future?"**

**First, important:** we have to separate three kinds of evidence:
1. **The data shows associations:** people who work overtime leave more often.
2. **XAI shows what the model looks at:** the model relies most on overtime.
3. **Real causes are not proven by this.** HR would need, for example, exit interviews or surveys.

So we phrase the recommendations as **hypotheses with a verification task**. The table is a **draft for discussion**:

| Finding | Possible measure | What HR should check first |
|---|---|---|
| Overtime: 30.5% vs 10.4%, most important feature globally | Review workload, limit or compensate overtime, add staff in strained roles (e.g. lab technicians: 50% attrition with overtime) | Is overtime the reason, or a sign of another problem such as understaffing? |
| First year: 34.9% | Better onboarding, mentoring, check-ins after 3, 6 and 12 months | Ask new joiners who leave for their reasons |
| Sales Reps: 39.8% | Review career paths and pay | Is it pay, pressure or lack of prospects? |
| Frequent travellers: 24.9% | Revise travel policy, rotation, remote options | Survey frequent travellers |
| Model: 64% recall, 35% precision | Use as an early-warning system at group level, **not** for decisions about individuals. Re-test on new, real data first. | Check data protection and fairness. Record exit reasons and dates systematically in future. |

**What can we learn from the PoC?**
- The data allows a useful early warning.
- The explanations are reliable, and we checked that.
- Overtime is the clearest lever.
- Real causes need additional data.

---

## Part 9: Questions the tutor will likely ask

To quiz yourself: cover the answer and think first.

| Question | Short answer |
|---|---|
| What is a hyperparameter? | A setting chosen **before** learning, for example `class_weight` or `max_iter`. The model does not learn it by itself. |
| Why is accuracy worse than the baseline? | The baseline always says "stays" and is right 84% of the time, but finds nobody who leaves. With imbalance, recall, precision and average precision matter more. |
| How did you handle the imbalance? | Stratified split and `class_weight="balanced"`. No data deleted, no synthetic data created. |
| Why not Random Forest? | We tested Random Forest and XGBoost. Logistic Regression had the best average precision. |
| Why LIME on a model you can read yourself? | LIME was assigned. And because the model is readable, we could check that LIME is right: all 24 reasons point in the same direction as the model. |
| How reliable is LIME in your case? | Stable across 10 repetitions, directions match the model. The local fit is only moderate (≈ 0.3), so we report directions rather than exact numbers. |
| What is the global method? | Permutation feature importance: shuffle a column and measure how much worse the model gets. SP-LIME is only a cross-check. |
| Why do local and global differ? | Global is the average over everyone. For a single person, another feature can dominate; see borderline case #2068 (job role). |
| Why is JobLevel = 1 a reason to stay? | It comes from the model, not from LIME. Job level, income and experience are closely related, and the model splits the effect between them. Don't interpret it alone. |
| Does this prove that overtime causes attrition? | No. The data shows an association; XAI shows what the model looks at. For causes, HR needs e.g. exit interviews. |
| Would you use the model for decisions about individuals? | No. Too many false alerts (only one in three is correct). As an early-warning system at group level, yes. |
| What happens if you change the threshold? | Higher threshold: fewer alerts but more missed leavers. From 0.50 to 0.60, 99 alerts disappear: 86 false alerts and 13 real hits (measured in cross-validation). |
