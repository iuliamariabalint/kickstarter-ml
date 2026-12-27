# Kickstarter Data Analysis

A university project developed for the **Data Modeling and Analysis for Management Decisions** course (MADDM).

The project analyzes Kickstarter crowdfunding campaigns through data preprocessing, machine learning, and data visualization, using **RapidMiner (Altair AI Studio), Python, and Power BI**.

## Dataset

**Source:** [Kickstarter Projects – Kaggle](https://www.kaggle.com/datasets/kemical/kickstarter-projects)

The original dataset contains **378,661 crowdfunding campaigns and 15 attributes**, including project categories, funding goals, pledged amounts, launch dates, countries, and campaign outcomes.

## Project Objectives

### O1 – Data Preprocessing

**Goal:** Prepare the Kickstarter dataset for machine learning.

The preprocessing workflows for classification and regression were implemented in **RapidMiner** and reproduced programmatically using **Python (pandas)**.

Main preprocessing steps:

- Generated additional features: campaign duration, launch year, and launch month.
- Removed campaigns without a final outcome and records with invalid launch dates.
- Combined unsuccessful campaign states into a single class for binary classification.
- Selected relevant features and excluded attributes that could introduce data leakage.
- Converted categorical attributes into numerical features using dummy encoding.
- Adapted the preprocessing workflow for regression by selecting a numerical target variable.

**Final datasets:**

**Binary classification:**
- 372,293 records
- 226 numerical predictors
- Target variable: `outcome`
- Two classes: `successful` and `not successful`

**Regression:**
- 372,293 records
- 226 numerical predictors
- Target variable: `usd_pledged_real` (total pledged amount in USD)
- Excluded post-launch attributes that could introduce data leakage.

### O2 – Machine Learning Models

**Goal:** Develop and evaluate models for two distinct machine learning problems.

The models were developed and evaluated in **RapidMiner**, with additional implementations in **Python (scikit-learn)**.

**Problem 1 – Binary Classification**

Predict whether a Kickstarter campaign will be successful using a **Decision Tree Classifier**.

- Target variable: `outcome`
- Tested different tree depths, splitting criteria, and prepruning configurations.
- Evaluated using stratified 10-fold cross-validation.
- Metrics: Accuracy, Precision, Recall, F1-score, and ROC AUC.

The best evaluated RapidMiner configuration used the **Gini index** and a maximum tree depth of **20**.

| Metric | RapidMiner | Python |
|---|---:|---:|
| Accuracy | 67.28% | 68.80% |
| Precision | 57.97% | 59.25% |
| Recall | 33.07% | 42.59% |
| F1-score | 42.10% | 49.56% |
| ROC AUC | 0.668 | 0.7147 |

**Problem 2 – Regression**

Predict the amount pledged to a Kickstarter campaign (`usd_pledged_real`) using a **Random Forest Regressor**.

- Tested different tree depths and prepruning configurations.
- Compared regression with and without a logarithmic transformation of the target variable.
- Evaluated using 10-fold cross-validation.
- Metrics: MAE, RMSE, RRSE, and Squared Correlation.

**Results for the selected Random Forest configurations:**

| Experiment | Platform | MAE (USD) | RMSE (USD) |
|---|---|---:|---:|
| Test 3 – Without log | RapidMiner | 12,459.80 | 86,570.93 |
| Test 3 – Without log | Python | 12,333.69 | 85,170.29 |
| Test 4 – With log | RapidMiner | 8,969.36 | 88,062.63 |
| Test 4 – With log | Python | 8,964.71 | 86,301.52 |

The logarithmic transformation significantly reduced MAE but slightly increased RMSE in both implementations, highlighting a trade-off between different error metrics.

The Python implementations and their evaluation results are available in the `O2_modeling` directory.

### O3 – Data Visualization

This stage focuses on exploring and visualizing Kickstarter campaign data using Power BI and Python.

### Data Preparation

The `O3_visualization/prepare_powerbi_data.py` script prepares the dataset for visualization, retaining relevant categorical, temporal, and financial attributes.

The analysis covers campaigns launched between 2009 and 2017, excluding the incomplete 2018 period. The resulting dataset contains **372,291 campaigns**.

### Power BI Dashboard

The Power BI report contains four visualizations:

- **Bar chart:** Success rates across Kickstarter main categories.
- **Line chart:** Number of campaigns launched each year.
- **Scatter plot:** Average funding goals versus average pledged amounts by category.
- **Donut chart:** Distribution of successful and unsuccessful campaigns.

A country slicer allows interactive filtering of all four charts.

### Python Dashboard – Plotly and Dash (Bonus)

The same analysis is implemented programmatically using Plotly and Dash.

The dashboard displays four interactive charts on a single web page. A country dropdown allows users to filter the dataset, automatically recalculating all four visualizations.

Country codes are mapped to readable names. Records with unidentified countries are labeled `Unknown country`.
### Running the Python Dashboard
Run the interactive dashboard:

```powershell
python kickstarter-ml/O3_visualization/Kickstarter_Dashboard.py
```

Open the dashboard in your browser:

`http://127.0.0.1:8050/`


## Python Dependencies

The Python implementations use **pandas, NumPy, matplotlib, scikit-learn, dash and plotly**.

The required libraries can be installed using:

`pip install -r requirements.txt`

## Dataset Availability

The original Kickstarter dataset is available on Kaggle through the link provided above.

Large CSV files are not included in this repository. The preprocessing scripts can be used to reproduce the prepared datasets from the original source.
