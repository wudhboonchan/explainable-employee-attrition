# Explainable Employee Attrition

This University of Passau AIBIS Exercise 2 project explores employee attrition in the fictional Passau MedCo case using synthetic IBM HR data.

## Start here

Open the [EDA notebook](Employee_Attrition_EDA.ipynb) on GitHub to read the saved tables, charts, and findings. The notebook describes the workforce, documents data quality and preparation decisions, and compares the percentage of employees who left by department, job role, overtime, business travel, and company tenure.

The [ML notebook](Employee_Attrition_ML.ipynb) compares classifiers and evaluates Logistic Regression. Its final cell exports `model_metrics.json` for the dashboard. The dashboard displays workforce findings and preliminary model performance. The [XAI notebook](Employee_Attrition_XAI.ipynb) uses the fitted model exported by the ML notebook to explain three test-set predictions with LIME and compare global feature importance. It also checks the LIME explanations for stability across random seeds, compares them with the model's coefficients, and uses SP-LIME as a LIME-based global cross-check against permutation feature importance. The dashboard's Model Explanations tab reads `xai_results.json` and the LIME images in `slide-assets`.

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

3. Keep the [dataset CSV](WA_Fn-UseC_-HR-Employee-Attrition.csv) beside the notebook. Select your Python kernel and run all cells from top to bottom.

## Work together on main

Pull the latest changes before editing, then commit and push to `main`. Coordinate with the team before editing a notebook. Work on separate files when editing in parallel, since rerunning a notebook can change its saved outputs and cause merge conflicts.

## Data source

The dataset contains 1,470 synthetic employee records. Percentages in the notebook describe the supplied records. Estimating annual turnover would require an observation period, and explaining why employees left would require additional evidence. [IBM HR Analytics Employee Attrition & Performance on Kaggle](https://www.kaggle.com/datasets/pavansubhasht/ibm-hr-analytics-attrition-dataset/data)
