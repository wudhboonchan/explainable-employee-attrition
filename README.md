# Explainable Employee Attrition

This University of Passau AIBIS Exercise 2 project explores employee attrition in the fictional Passau MedCo case using synthetic IBM HR data.

## Start here

Open the [EDA notebook](Exercise%202%20-%20Employee%20Attrition%20EDA.ipynb) on GitHub to read the saved tables, charts, and findings. The notebook describes the workforce, documents data quality and preparation decisions, and compares recorded departures by department, job role, overtime, business travel, and company tenure.

The current repository contains the EDA and a Streamlit workforce dashboard. The next stage is to train and evaluate a classifier, explain three individual predictions with LIME, and assess overall feature importance using permutation feature importance.

## Run the dashboard

From the repository folder, in a Python 3 environment, run:

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Open the local URL shown in the terminal. Press Ctrl+C in that terminal to stop the dashboard.

## Run the notebook locally

1. Clone the repository and open its root folder in Jupyter or VS Code.
2. Use a Python 3 environment with pandas, Matplotlib, SciPy, and a Jupyter kernel. Install them if needed.

   ```bash
   python -m pip install pandas matplotlib scipy ipykernel
   ```

3. Keep the [dataset CSV](WA_Fn-UseC_-HR-Employee-Attrition.csv) beside the notebook. Select your Python kernel and run all cells from top to bottom.

## Work together on main

Pull the latest changes before editing, then commit and push to `main`. Coordinate with the team before editing a notebook. Work on separate files when editing in parallel, since rerunning a notebook can change its saved outputs and cause merge conflicts.

## Data source

The dataset contains 1,470 synthetic employee records. Percentages in the notebook describe the supplied records. Estimating annual turnover would require an observation period, and explaining why employees left would require additional evidence. [IBM HR Analytics Employee Attrition & Performance on Kaggle](https://www.kaggle.com/datasets/pavansubhasht/ibm-hr-analytics-attrition-dataset/data)
