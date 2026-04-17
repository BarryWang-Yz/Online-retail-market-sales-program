# Expected Outputs

Your notebooks should generate the following output files in this folder:

- `merged_train.csv`
- `markdown_holiday_impact.csv`
- `department_forecast.csv`

Optional supporting outputs:

- `eda_monthly_sales.csv`
- `holiday_summary.csv`
- `feature_importance.csv`

Main file expectations:

## `merged_train.csv`
Required columns:
- `Store`
- `Dept`
- `Date`
- `Weekly_Sales`
- `IsHoliday`
- `Type`
- `Size`
- `Temperature`
- `Fuel_Price`
- `CPI`
- `Unemployment`
- `MarkDown1`
- `MarkDown2`
- `MarkDown3`
- `MarkDown4`
- `MarkDown5`
- `Year`
- `Month`
- `WeekOfYear`
- `TotalMarkdown`
- `HasMarkdown`

## `markdown_holiday_impact.csv`
Required columns:
- `Store`
- `Dept`
- `Holiday_Weeks`
- `NonHoliday_Weeks`
- `Holiday_Avg_Sales`
- `NonHoliday_Avg_Sales`
- `Holiday_Markdown_Avg`
- `Markdown_Effect`
- `Priority`

## `department_forecast.csv`
Required columns:
- `Store`
- `Dept`
- `Date`
- `Predicted_Weekly_Sales`
