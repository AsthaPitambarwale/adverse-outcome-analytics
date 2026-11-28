# Emergency Department Adverse Outcome Analytics

An interactive healthcare analytics dashboard built with **Python, Pandas, Plotly, and Streamlit**. The project explores emergency department (ED) visit data to understand which patient characteristics and clinical indicators are associated with an adverse outcome.

> **Project type:** Data analytics / statistical case study. This repository does not contain a trained machine-learning model and does not generate individual patient risk predictions.

## Dashboard preview

Run the app locally to explore:
- Overall patient visits and adverse outcome rate
- Adverse outcome distribution
- Adverse outcome rate by triage level
- Outcome distribution across age groups and gender
- Clinical indicators such as heart rate, systolic blood pressure, SpO₂, GCS, pain score, and comorbidity index
- ED length of stay and arrival patterns
- Interactive filters and filtered-data export

## Key findings from the supplied analysis

The accompanying Jupyter Notebook reports the following findings for **149,568 cleaned visits**:

1. Approximately **40.8%** of visits were labelled as adverse outcomes.
2. The adverse outcome proportion varied by triage level: approximately **87% at level 1** and **24% at level 5**. In this dataset, level 1 is the most urgent.
3. The reported adverse outcome proportion was higher in older age groups, reaching approximately **74% for patients aged 75+**.
4. Adverse-outcome visits had lower average GCS, systolic blood pressure, and oxygen saturation, and higher average heart rate and pain score.
5. The reported adverse outcome proportion was **44.8% for males** and **36.6% for females**.
6. The mean ED length of stay was approximately **253.5 minutes**, around 13.5 minutes above the 240-minute comparison target used in the notebook.

These are descriptive/statistical associations from this dataset, not proof of causation. Interpret them in the context of the dataset and its definitions.

## Tech stack

- **Python** – application and analysis
- **Pandas** – data loading, cleaning, filtering, and aggregation
- **Streamlit** – interactive web dashboard
- **Plotly** – interactive charts
- **Jupyter Notebook** – exploratory analysis and statistical testing

## Repository structure

```text
adverse-outcome-analytics/
├── app.py
├── cleaned_ed_data.csv
├── reduced_data.csv
├── ED_Case_Study.ipynb
├── ED_Case_Study.pptx
├── Emergency Visit Patient Journey Infographic.png
├── charts/
│   ├── 1_adverse_pie.png
│   ├── 2_triage_bar.png
│   ├── 3_age_group_bar.png
│   ├── 4_stay_time_histogram.png
│   ├── 5_gcs_boxplot.png
│   ├── 6_age_comorbidity_scatter.png
│   ├── 7_arrivals_line.png
│   └── 8_triage_gender_line.png
├── requirements.txt
└── README.md
```

## Run locally

### 1. Clone the repository

```bash
git clone https://github.com/YOUR-USERNAME/adverse-outcome-analytics.git
cd adverse-outcome-analytics
```

### 2. Create and activate a virtual environment (recommended)

**Windows**
```bash
python -m venv .venv
.venv\Scripts\activate
```

**macOS / Linux**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Start the dashboard

```bash
streamlit run app.py
```

Streamlit will print a local URL, usually `http://localhost:8501`, which you can open in your browser.

## Dataset

The app loads `cleaned_ed_data.csv` from the same directory as `app.py`. If that file is not present, it attempts to load `reduced_data.csv`.

The cleaned dataset in this project contains 149,568 rows and 20 columns. The notebook documents steps including:
- Standardizing categorical text values
- Converting invalid numeric strings to missing values
- Removing duplicate rows and duplicate encounter IDs
- Replacing impossible values with missing values
- Median imputation for numeric columns and mode imputation for selected categorical columns
- Saving the cleaned dataset for subsequent analysis

**Data provenance:** Add the original dataset source, license, and any applicable usage restrictions here before publishing. Do not upload real patient-identifiable or confidential health information to a public repository. Confirm that you have permission to share the included data.

## Statistical work in the notebook

The case study includes descriptive statistics, proportions, visual exploration, probability distributions, a Central Limit Theorem demonstration, a confidence interval for mean ED stay, and hypothesis tests (one-sample t-test, Welch two-sample t-test, one-way ANOVA, two-proportion z-test, and chi-square test).

## Limitations and responsible use

- The dashboard is an educational analytics project, not a medical device or clinical decision-support system.
- The dataset's exact provenance and operational definition of `adverse_outcome` should be documented by the project owner.
- Observational associations do not demonstrate that a factor causes an outcome.
- The dashboard does not train or validate a predictive model.
- Findings should not be generalized to other hospitals or patient populations without validation.

## Future improvements

- Document the source, license, and definition of the outcome label.
- Add automated data-quality checks and unit tests.
- Add confidence intervals to subgroup rates.
- Add a reproducible analysis pipeline and data dictionary.
- If appropriate data and clinical governance are available, develop and externally validate a predictive model as a separate project.

## Author

**Your Name**  
Astha Pitambarwale
