from pathlib import Path
import math
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
RAW_DIR = BASE_DIR / "data" / "raw"
OUTPUT_DIR = BASE_DIR / "outputs"

RAW_CANDIDATES = {
    "train": ["train.csv", "sales data-set.csv"],
    "test": ["test.csv"],
    "features": ["features.csv"],
    "stores": ["stores.csv", "stores data-set.csv", "store.csv"],
}

STAGE1_REQUIRED = [
    "Store",
    "Dept",
    "Date",
    "Weekly_Sales",
    "IsHoliday",
    "Type",
    "Size",
    "Temperature",
    "Fuel_Price",
    "CPI",
    "Unemployment",
    "MarkDown1",
    "MarkDown2",
    "MarkDown3",
    "MarkDown4",
    "MarkDown5",
    "Year",
    "Month",
    "WeekOfYear",
    "TotalMarkdown",
    "HasMarkdown",
]

STAGE2_REQUIRED = [
    "Store",
    "Dept",
    "Holiday_Weeks",
    "NonHoliday_Weeks",
    "Holiday_Avg_Sales",
    "NonHoliday_Avg_Sales",
    "Holiday_Markdown_Avg",
    "Markdown_Effect",
    "Priority",
]

STAGE3_REQUIRED = [
    "Store",
    "Dept",
    "Date",
    "Predicted_Weekly_Sales",
]


def _find_file(kind: str):
    for name in RAW_CANDIDATES[kind]:
        path = RAW_DIR / name
        if path.exists():
            return path
    return None


def _safe_read_csv(path: Path):
    return pd.read_csv(path)


def _result(ok: bool, message: str):
    return {"ok": ok, "message": message}


def validate_raw_files():
    checks = []
    for kind in RAW_CANDIDATES:
        path = _find_file(kind)
        checks.append(_result(path is not None, f"raw_{kind}: {path.name if path else 'missing'}"))
    return checks


def validate_stage_1():
    checks = validate_raw_files()
    merged_path = OUTPUT_DIR / "merged_train.csv"
    if not merged_path.exists():
        checks.append(_result(False, "merged_train.csv is missing"))
        return checks

    df = _safe_read_csv(merged_path)
    missing_cols = [col for col in STAGE1_REQUIRED if col not in df.columns]
    checks.append(_result(len(missing_cols) == 0, f"stage1_required_columns_missing: {missing_cols if missing_cols else 'none'}"))

    key_cols = ["Store", "Dept", "Date", "Weekly_Sales"]
    null_count = int(df[key_cols].isnull().sum().sum()) if all(col in df.columns for col in key_cols) else -1
    checks.append(_result(null_count == 0, f"stage1_key_nulls: {null_count}"))

    duplicate_count = int(df.duplicated(subset=["Store", "Dept", "Date"]).sum()) if all(col in df.columns for col in ["Store", "Dept", "Date"]) else -1
    checks.append(_result(duplicate_count == 0, f"stage1_duplicate_store_dept_date: {duplicate_count}"))

    if "TotalMarkdown" in df.columns:
        has_negative_markdown = bool((df["TotalMarkdown"].fillna(0) < 0).any())
        checks.append(_result(not has_negative_markdown, f"stage1_negative_total_markdown: {has_negative_markdown}"))

    return checks


def validate_stage_2():
    checks = []
    impact_path = OUTPUT_DIR / "markdown_holiday_impact.csv"
    if not impact_path.exists():
        checks.append(_result(False, "markdown_holiday_impact.csv is missing"))
        return checks

    df = _safe_read_csv(impact_path)
    missing_cols = [col for col in STAGE2_REQUIRED if col not in df.columns]
    checks.append(_result(len(missing_cols) == 0, f"stage2_required_columns_missing: {missing_cols if missing_cols else 'none'}"))

    checks.append(_result(len(df) > 0, f"stage2_row_count: {len(df)}"))

    if "Priority" in df.columns:
        valid_priority = df["Priority"].isin(["High", "Medium", "Low"]).all()
        checks.append(_result(bool(valid_priority), f"stage2_priority_values_valid: {bool(valid_priority)}"))

    if "Markdown_Effect" in df.columns:
        finite_values = df["Markdown_Effect"].dropna().map(lambda x: math.isfinite(float(x))).all()
        checks.append(_result(bool(finite_values), f"stage2_markdown_effect_finite: {bool(finite_values)}"))

    return checks


def validate_stage_3():
    checks = []
    test_path = _find_file("test")
    forecast_path = OUTPUT_DIR / "department_forecast.csv"

    if test_path is None:
        checks.append(_result(False, "test.csv is missing from data/raw"))
        return checks

    if not forecast_path.exists():
        checks.append(_result(False, "department_forecast.csv is missing"))
        return checks

    test_df = _safe_read_csv(test_path)
    forecast_df = _safe_read_csv(forecast_path)

    missing_cols = [col for col in STAGE3_REQUIRED if col not in forecast_df.columns]
    checks.append(_result(len(missing_cols) == 0, f"stage3_required_columns_missing: {missing_cols if missing_cols else 'none'}"))

    checks.append(_result(len(test_df) == len(forecast_df), f"stage3_row_count_match: test={len(test_df)}, forecast={len(forecast_df)}"))

    if all(col in forecast_df.columns for col in STAGE3_REQUIRED):
        key_nulls = int(forecast_df[STAGE3_REQUIRED].isnull().sum().sum())
        checks.append(_result(key_nulls == 0, f"stage3_key_nulls: {key_nulls}"))

        dup_count = int(forecast_df.duplicated(subset=["Store", "Dept", "Date"]).sum())
        checks.append(_result(dup_count == 0, f"stage3_duplicate_store_dept_date: {dup_count}"))

        negative_preds = int((forecast_df["Predicted_Weekly_Sales"] < 0).sum())
        checks.append(_result(negative_preds == 0, f"stage3_negative_predictions: {negative_preds}"))

    return checks


def run_all_checks():
    return {
        "raw": validate_raw_files(),
        "stage_1": validate_stage_1(),
        "stage_2": validate_stage_2(),
        "stage_3": validate_stage_3(),
    }


def summarize_checks(checks):
    rows = []
    for section, items in checks.items():
        for item in items:
            rows.append({
                "section": section,
                "ok": item["ok"],
                "message": item["message"],
            })
    return pd.DataFrame(rows)


if __name__ == "__main__":
    summary = summarize_checks(run_all_checks())
    print(summary.to_string(index=False))
