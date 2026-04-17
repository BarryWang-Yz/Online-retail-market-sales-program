import sys
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

PROJECT_DIR = Path(__file__).resolve().parents[1]
if str(PROJECT_DIR) not in sys.path:
    sys.path.append(str(PROJECT_DIR))

from validate_results import run_all_checks, summarize_checks

OUTPUT_DIR = PROJECT_DIR / 'outputs'
REPORT_PATH = PROJECT_DIR / '05_Business_Report.md'
SUMMARY_GUIDE_PATH = PROJECT_DIR / '06_Final_Summary_Guide.md'

st.set_page_config(
    page_title='ERP Retail Analytics Review',
    page_icon='🏭',
    layout='wide',
    initial_sidebar_state='expanded'
)


def read_csv_if_exists(path: Path):
    if path.exists():
        return pd.read_csv(path)
    return None


def read_text_if_exists(path: Path):
    if path.exists():
        return path.read_text()
    return ''


checks_df = summarize_checks(run_all_checks())
merged_df = read_csv_if_exists(OUTPUT_DIR / 'merged_train.csv')
impact_df = read_csv_if_exists(OUTPUT_DIR / 'markdown_holiday_impact.csv')
forecast_df = read_csv_if_exists(OUTPUT_DIR / 'department_forecast.csv')
report_text = read_text_if_exists(REPORT_PATH)
summary_guide_text = read_text_if_exists(SUMMARY_GUIDE_PATH)

st.sidebar.title('🏭 ERP Review Dashboard')
page = st.sidebar.radio(
    'View',
    [
        'Overview',
        'Stage 1 · Data Preparation',
        'Stage 2 · Markdown Impact',
        'Stage 3 · Forecast Review',
        'Final Summary Support'
    ]
)

st.sidebar.markdown('---')
st.sidebar.markdown('### Validation Snapshot')
for section in ['raw', 'stage_1', 'stage_2', 'stage_3']:
    section_ok = bool(checks_df.loc[checks_df['section'] == section, 'ok'].all()) if not checks_df.empty else False
    st.sidebar.write(f"{'✅' if section_ok else '❌'} {section}")

st.title('ERP Retail Analytics Case Review')
st.caption('Use this dashboard after completing the notebook tasks and generating outputs.')

if page == 'Overview':
    col1, col2, col3 = st.columns(3)
    col1.metric('Stage 1 rows', 0 if merged_df is None else len(merged_df))
    col2.metric('Stage 2 rows', 0 if impact_df is None else len(impact_df))
    col3.metric('Stage 3 rows', 0 if forecast_df is None else len(forecast_df))

    st.markdown('---')
    st.subheader('Project Targets')
    st.markdown('1. Predict department-wide sales for each store for the following year')
    st.markdown('2. Model the effects of markdowns on holiday weeks')
    st.markdown('3. Provide recommended actions based on the insights drawn, prioritized by business impact')

    st.markdown('---')
    st.subheader('Validation Results')
    st.dataframe(checks_df, use_container_width=True, hide_index=True)

    if merged_df is not None:
        st.markdown('---')
        st.subheader('Quick ERP Metrics')
        m1, m2, m3, m4 = st.columns(4)
        m1.metric('Stores', merged_df['Store'].nunique() if 'Store' in merged_df.columns else 0)
        m2.metric('Departments', merged_df['Dept'].nunique() if 'Dept' in merged_df.columns else 0)
        m3.metric('Holiday Share', f"{merged_df['IsHoliday'].mean() * 100:.1f}%" if 'IsHoliday' in merged_df.columns else 'N/A')
        m4.metric('Avg Weekly Sales', f"{merged_df['Weekly_Sales'].mean():,.0f}" if 'Weekly_Sales' in merged_df.columns else 'N/A')

elif page == 'Stage 1 · Data Preparation':
    st.subheader('Stage 1 Review')
    if merged_df is None:
        st.warning('`outputs/merged_train.csv` is missing.')
    else:
        left, right = st.columns([2, 1])
        with left:
            st.dataframe(merged_df.head(20), use_container_width=True, hide_index=True)
        with right:
            st.metric('Rows', len(merged_df))
            st.metric('Columns', len(merged_df.columns))
            duplicate_keys = int(merged_df.duplicated(subset=['Store', 'Dept', 'Date']).sum()) if all(col in merged_df.columns for col in ['Store', 'Dept', 'Date']) else 0
            st.metric('Duplicate Keys', duplicate_keys)

        st.markdown('---')
        st.subheader('Missing Values')
        missing = merged_df.isnull().sum().sort_values(ascending=False).reset_index()
        missing.columns = ['column', 'missing_count']
        st.dataframe(missing.head(15), use_container_width=True, hide_index=True)

        if all(col in merged_df.columns for col in ['Month', 'Weekly_Sales']):
            monthly = merged_df.groupby('Month', as_index=False)['Weekly_Sales'].mean()
            fig = px.bar(monthly, x='Month', y='Weekly_Sales', title='Average Weekly Sales by Month')
            st.plotly_chart(fig, use_container_width=True)

elif page == 'Stage 2 · Markdown Impact':
    st.subheader('Stage 2 Review')
    if impact_df is None:
        st.warning('`outputs/markdown_holiday_impact.csv` is missing.')
    else:
        st.dataframe(impact_df.head(30), use_container_width=True, hide_index=True)

        if 'Priority' in impact_df.columns:
            priority_counts = impact_df['Priority'].value_counts().reset_index()
            priority_counts.columns = ['Priority', 'Count']
            fig = px.bar(priority_counts, x='Priority', y='Count', title='Priority Distribution')
            st.plotly_chart(fig, use_container_width=True)

        required_cols = {'Markdown_Effect', 'Holiday_Avg_Sales', 'Store', 'Dept'}
        if required_cols.issubset(impact_df.columns):
            top_impact = impact_df.sort_values('Markdown_Effect', ascending=False).head(20).copy()
            top_impact['StoreDept'] = top_impact['Store'].astype(str) + '-' + top_impact['Dept'].astype(str)
            fig = px.bar(top_impact, x='StoreDept', y='Markdown_Effect', color='Holiday_Avg_Sales', title='Top Markdown-Sensitive Store-Department Areas')
            st.plotly_chart(fig, use_container_width=True)

elif page == 'Stage 3 · Forecast Review':
    st.subheader('Stage 3 Review')
    if forecast_df is None:
        st.warning('`outputs/department_forecast.csv` is missing.')
    else:
        st.dataframe(forecast_df.head(30), use_container_width=True, hide_index=True)

        if 'Predicted_Weekly_Sales' in forecast_df.columns:
            c1, c2, c3 = st.columns(3)
            c1.metric('Forecast Rows', len(forecast_df))
            c2.metric('Min Prediction', f"{forecast_df['Predicted_Weekly_Sales'].min():,.2f}")
            c3.metric('Max Prediction', f"{forecast_df['Predicted_Weekly_Sales'].max():,.2f}")

            fig = px.histogram(forecast_df, x='Predicted_Weekly_Sales', nbins=40, title='Distribution of Predicted Weekly Sales')
            st.plotly_chart(fig, use_container_width=True)

            if {'Store', 'Dept', 'Predicted_Weekly_Sales'}.issubset(forecast_df.columns):
                top_forecast = forecast_df.groupby(['Store', 'Dept'], as_index=False)['Predicted_Weekly_Sales'].sum()
                top_forecast = top_forecast.sort_values('Predicted_Weekly_Sales', ascending=False).head(20)
                top_forecast['StoreDept'] = top_forecast['Store'].astype(str) + '-' + top_forecast['Dept'].astype(str)
                fig = px.bar(top_forecast, x='StoreDept', y='Predicted_Weekly_Sales', title='Top Forecasted Store-Department Totals')
                st.plotly_chart(fig, use_container_width=True)

elif page == 'Final Summary Support':
    st.subheader('Final Summary Support')
    st.markdown('Use this page when writing `05_Business_Report.md`.')

    st.markdown('---')
    st.markdown('### Executive Report Template')
    if report_text:
        st.markdown(report_text)
    else:
        st.info('`05_Business_Report.md` not found.')

    st.markdown('---')
    st.markdown('### Summary Guide')
    if summary_guide_text:
        st.markdown(summary_guide_text)
    else:
        st.info('`06_Final_Summary_Guide.md` not found.')
