# 📋 ERP Business Context & Problem Definition

## Company Background

### About the Company

**NorthStar Retail Group** is a multi-store general merchandise retailer operating 45 physical stores across several regions. Each store contains multiple departments with different seasonal patterns, pricing behavior, and promotional sensitivity.

The company is midway through an ERP transformation designed to integrate:

- finance planning
- merchandising decisions
- store operations
- promotional management
- supply chain replenishment

The ERP program office wants to establish a repeatable analytics workflow that planning teams can use during annual budgeting and in-season decision support.

---

## Problem Statement

### Current ERP Planning Pain Points

The business currently faces three planning problems:

1. **Department planning is not granular enough**
   - forecasts are often made at store level instead of store-department level
   - this creates inaccurate labor, replenishment, and budgeting decisions

2. **Markdown decisions are reactive**
   - promotional markdowns are applied without a clear view of which departments benefit most
   - holiday weeks may amplify markdown effects, but the business lacks evidence

3. **Recommendations are not prioritized by impact**
   - executives receive descriptive reports, but not a ranked list of actions tied to revenue and planning implications

---

## Target Business Outcomes

The project must directly address the following three questions:

1. **Forecasting**
   - Predict department-wide sales for each store for the following year

2. **Markdown impact**
   - Model the effects of markdowns on holiday weeks

3. **Decision support**
   - Provide recommended actions based on the insights drawn, prioritizing the largest business impact

---

## ERP Framing

This is not only a forecasting exercise. It is an ERP planning case.

The analysis should support decisions in these ERP domains:

| ERP Function | Decision Need |
|--------------|---------------|
| **Finance** | Annual budget planning and forecast accuracy |
| **Merchandising** | Department-level markdown and promotion planning |
| **Supply Chain** | Inventory allocation by store and department |
| **Store Operations** | Labor and execution planning for holiday periods |
| **Executive Leadership** | Prioritized actions with measurable business impact |

---

## Dataset Overview

The Kaggle dataset is based on historical retail sales data across 45 stores and multiple departments. The core files typically include:

- `train.csv`
- `test.csv`
- `features.csv`
- `stores.csv`

Expected fields include:

| Field | Role in Analysis |
|-------|------------------|
| `Store` | Store identifier |
| `Dept` | Department identifier |
| `Date` | Weekly date |
| `Weekly_Sales` | Forecast target |
| `IsHoliday` | Holiday-week indicator |
| `MarkDown1` to `MarkDown5` | Promotional markdown signals |
| `Temperature` | External operating context |
| `Fuel_Price` | Regional economic proxy |
| `CPI` | Consumer price context |
| `Unemployment` | Local economic context |
| `Type` | Store type |
| `Size` | Store size |

---

## Analytical Expectations

### Stage 1: Data Preparation

The student should:

- merge sales, features, and store data
- inspect nulls and duplicate business keys
- engineer time-based and markdown-based features
- build a clean ERP-ready training table

### Stage 2: Markdown & Holiday Analysis

The student should:

- compare holiday vs non-holiday sales behavior
- analyze markdown intensity during holiday weeks
- identify which store-department combinations appear most sensitive to markdowns

### Stage 3: Department Forecasting

The student should:

- define a forecasting feature set
- choose and justify a modeling approach
- generate store-department predictions for the required horizon

### Stage 4: Executive Recommendations

The student should:

- connect technical findings to ERP planning decisions
- rank business actions by expected impact
- explain trade-offs and operational implications

---

## Success Criteria

| Objective | Validation Standard |
|-----------|---------------------|
| Data preparation completed | `outputs/merged_train.csv` exists with required columns |
| Markdown analysis completed | `outputs/markdown_holiday_impact.csv` exists and is structurally valid |
| Forecast completed | `outputs/department_forecast.csv` exists and matches test-row structure |
| Business interpretation completed | `05_Business_Report.md` contains prioritized ERP recommendations |

---

## Constraints

- the project should rely on the provided Kaggle data only
- the student must write the core analysis code independently
- the notebook templates should guide, not solve, the case
- minimum technology coverage must include `numpy`, `pandas`, and plotting

---

## Deliverables

1. **ERP-ready merged dataset**
2. **Markdown impact summary**
3. **Department-level forecast output**
4. **Executive recommendation report**
5. **Dashboard-based result review**

---

This document defines the commercial frame of the case. Every chart, table, and conclusion in the project should connect back to ERP planning and operational decision-making.
