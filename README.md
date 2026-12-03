# Explainable Employee Attrition

This University of Passau AIBIS Exercise 2 project explores employee attrition in the fictional Passau MedCo case using synthetic IBM HR data.

## Start here

Open the [EDA notebook](Employee_Attrition_EDA.ipynb) on GitHub to read the saved tables, charts, and findings. The notebook describes the workforce, documents data quality and preparation decisions, and compares the percentage of employees who left by department, job role, overtime, business travel, and company tenure.

The [ML notebook](Employee_Attrition_ML.ipynb) selects a Random Forest configuration using training folds, evaluates it on the test split, and exports the fitted forest and `model_metrics.json`. The [XAI notebook](Employee_Attrition_XAI.ipynb) explains three forest predictions with LIME, checks the local fit, score gap and stability, and compares permutation feature importance with aggregated LIME. Its final cell exports `xai_results.json` and the charts in `slide-assets`. The presentation dashboard shows a fixed snapshot of the reviewed results in `dashboard.html`.

## Run the dashboard

From the repository folder, in a Python 3 environment, run:

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Open the local URL shown in the terminal. Press Ctrl+C in that terminal to stop the dashboard.

## Run the notebook locally

1. Clone the repository and open its root folder in Jupyter or VS Code.
2. Use a Python 3 environment and install the notebook packages. `requirements-notebooks.txt` pins scikit-learn 1.7.2 because the XAI notebook only loads `xai_model.joblib` with the version that exported it. `requirements.txt` stays limited to the dashboard, which Streamlit Community Cloud installs.

   ```bash
   python -m pip install -r requirements-notebooks.txt
   ```

3. From the repository root, run `python run_notebooks.py`. In VS Code, select the Python interpreter, then choose **Tasks: Run Task** → **Run ML and XAI locally**. Save any notebook edits before starting the task.
4. Open the executed notebooks and generated files in the run directory printed in the terminal, under `.local-runs/`. Use the notebooks in that directory for interactive reruns. The Random Forest grid and SP-LIME can each take several minutes.

To update the published notebooks and dashboard data, open the repository notebooks and run ML followed by XAI there. Review the saved notebooks, model, metrics and slide assets together before committing.

## Work together on main

Pull the latest changes before editing, then commit and push to `main`. Coordinate with the team before editing a notebook. Work on separate files when editing in parallel, since rerunning a notebook can change its saved outputs and cause merge conflicts.

## Data source

The dataset contains 1,470 synthetic employee records. Percentages in the notebook describe the supplied records. Estimating annual turnover would require an observation period, and explaining why employees left would require additional evidence. [IBM HR Analytics Employee Attrition & Performance on Kaggle](https://www.kaggle.com/datasets/pavansubhasht/ibm-hr-analytics-attrition-dataset/data)
