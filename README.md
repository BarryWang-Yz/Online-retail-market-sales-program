# 🏭 ERP Retail Analytics Case Project

## Executive Summary

This project is a student-led ERP analytics case built on the Kaggle retail forecasting dataset: `https://www.kaggle.com/datasets/manjeetsingh/retaildataset`.

The project is designed for portfolio and graduate-school applications. It focuses on business framing, structured analysis, reproducible outputs, and executive communication.

You are expected to complete the core analysis code yourself. This project provides:

- the ERP business context
- notebook scaffolding and coding prompts
- output specifications
- validation checks
- a final recommendation template

---

## 🎯 Target Business Questions

This case is built around three required outcomes:

1. Predict department-wide sales for each store for the following year
2. Model the effects of markdowns on holiday weeks
3. Provide recommended actions based on the insights drawn, with prioritization based on largest business impact

---

## 🏢 ERP Scenario

The retailer has recently launched an ERP transformation program to unify planning across store operations, finance, merchandising, and supply chain.

The ERP leadership team wants a pilot analytics workflow that can support:

- weekly sales planning by store and department
- holiday markdown decision support
- more accurate budgeting and replenishment decisions
- executive prioritization of operational actions

Your role is to act as a junior analyst supporting the ERP program office.

---

## 📦 Dataset Basis

The project uses the Kaggle retail forecasting data with the following expected files:

- `train.csv` or `sales data-set.csv`
- `test.csv`
- `features.csv`
- `stores.csv` or `stores data-set.csv`

Core fields(columns) referenced in this case include:

- `Store`
- `Dept`
- `Date`
- `Weekly_Sales`
- `IsHoliday`
- `Temperature`
- `Fuel_Price`
- `CPI`
- `Unemployment`
- `MarkDown1` to `MarkDown5`
- `Type`
- `Size`

---

## 📁 Project Structure

```text
business_case_project/
├── README.md
├── 01_Business_Context.md
├── 02_ERP_Data_Preparation.ipynb
├── 03_Markdown_Impact_Analysis.ipynb
├── 04_Department_Sales_Forecasting.ipynb
├── 05_Business_Report.md
├── 06_Final_Summary_Guide.md
├── validate_results.py
├── data/
│   └── raw/
│       └── README.md
├── outputs/
│   └── README.md
└── dashboard/
    ├── app.py
    └── review_app.py
```

Legacy files from the previous business case can be ignored.

---

## 🧪 Technical Requirements

The minimum technical coverage for this case is:

- `numpy`
- `pandas`
- `matplotlib` or `plotly`

Recommended additional tools:

- `seaborn`
- `scikit-learn`
- `streamlit`

---

## 🧭 What You Must Complete Yourself

### Stage 1: Data Preparation

- load the raw CSV files
- merge training, feature, and store tables
- inspect missing values and duplicated keys
- engineer date and markdown features
- export `outputs/merged_train.csv`

### Stage 2: Markdown Impact Analysis

- compare holiday vs non-holiday sales
- quantify markdown effects for store-department combinations
- identify high-priority markdown-sensitive departments
- export `outputs/markdown_holiday_impact.csv`

### Stage 3: Forecasting

- prepare train/test design matrices
- build a forecasting approach for department sales
- produce next-period predictions for the test set
- export `outputs/department_forecast.csv`

### Stage 4: Executive Summary

- rank business recommendations by impact
- connect findings back to ERP planning decisions
- finish `05_Business_Report.md`

---

## ✅ Validation Workflow

This project includes result validation through `validate_results.py`.

Validation covers:

- raw file presence
- required output files
- required output columns
- missing key fields
- duplicate business keys
- negative prediction checks
- basic structural sanity checks

Run it with:

```bash
python validate_results.py
```

---

## 🚀 Quick Start

### 1. Put the dataset in the raw folder

```text
business_case_project/data/raw/
```

### 2. Work through the notebooks in order

- `02_ERP_Data_Preparation.ipynb`
- `03_Markdown_Impact_Analysis.ipynb`
- `04_Department_Sales_Forecasting.ipynb`

### 3. Validate outputs

```bash
python validate_results.py
```

### 4. Launch the dashboard

```bash
streamlit run dashboard/review_app.py
```

---

## 📊 Expected Outputs

### `outputs/merged_train.csv`

This file should contain the merged ERP-ready training dataset, including engineered date and markdown fields.

### `outputs/markdown_holiday_impact.csv`

This file should summarize where markdowns appear to matter most during holiday weeks.

### `outputs/department_forecast.csv`

This file should contain store-department-date level predictions for the required forecast horizon.

---

## 🎓 Why This Project Works for Applications

This case demonstrates:

- business framing in an ERP setting
- structured data preparation across multiple tables
- forecasting and causal-style business analysis
- visual communication of results
- executive-level recommendation writing

It is more portfolio-ready than a pure coding drill because it combines technical execution with commercial reasoning.

---

## 📚 References

1. Kaggle - Retail Data Analytics
2. Walmart-style store and department forecasting case materials
3. ERP planning concepts in merchandising, finance, and operations

---

## 👤 Author

**[Your Name]**

- Graduate School Track: Economics / Data / Business Analytics
- Contact: [your.email@example.com]
- LinkedIn: [your-linkedin-profile]

---

This project is intended to be presented as a complete business analysis case rather than a fully pre-solved coding exercise.
