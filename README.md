# kickstarter-ml
# Kickstarter Data Analysis

A university project developed for the **Data Modeling and Analysis for Management Decisions** course (MADDM).

The project analyzes Kickstarter crowdfunding campaigns through data preprocessing, machine learning, and data visualization, using **RapidMiner (Altair AI Studio), Python, and Power BI**.

## Dataset

**Source:** [Kickstarter Projects – Kaggle](https://www.kaggle.com/datasets/kemical/kickstarter-projects)

The original dataset contains **378,661 crowdfunding campaigns and 15 attributes**, including project categories, funding goals, pledged amounts, launch dates, countries, and campaign outcomes.

## Project Objectives

### O1 – Data Preprocessing ✅ Completed

**Goal:** Prepare the Kickstarter dataset for machine learning.

The preprocessing workflow was implemented in **RapidMiner** and reproduced programmatically using **Python (pandas)**.

Main preprocessing steps:
- Generated additional features: campaign duration, launch year, and launch month.
- Removed campaigns without a final outcome and records with invalid launch dates.
- Combined unsuccessful campaign states into a single class for binary classification.
- Selected relevant features and excluded attributes that could introduce data leakage.
- Converted categorical attributes into numerical features using dummy encoding.

**Final dataset:**
- 372,293 records
- 226 numerical predictors
- 1 target variable (`outcome`)
- Two classes: `successful` and `not successful`

### O2 – Machine Learning Models ⏳ 

**Goal:** Develop and evaluate models for two distinct machine learning problems.

### O3 – Data Visualization ⏳ To Do

**Goal:** Explore and visualize the Kickstarter dataset through an analytical dashboard.

## Dataset Availability

The original Kickstarter dataset is available on Kaggle through the link provided above.

Large CSV files are not included in this repository. The preprocessing scripts can be used to reproduce the prepared dataset from the original source.
