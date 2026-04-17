"""
📊 E-Commerce Customer Analytics Dashboard

Interactive dashboard for exploring customer segments, sales trends, and business insights.

Run with: streamlit run app.py
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime, timedelta

st.set_page_config(
    page_title="Customer Analytics Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    .metric-card {
        background-color: #f0f2f6;
        border-radius: 10px;
        padding: 20px;
        text-align: center;
    }
    .stMetric > div {
        background-color: #ffffff;
        border-radius: 5px;
        padding: 10px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
</style>
""", unsafe_allow_html=True)

@st.cache_data
def load_data():
    """Load and prepare data"""
    try:
        df = pd.read_excel('../../data/Online Retail.xlsx')
    except:
        df = pd.read_excel('../data/Online Retail.xlsx')
    
    df = df.dropna(subset=['CustomerID'])
    df = df[df['Quantity'] > 0]
    df = df[df['UnitPrice'] > 0]
    df['CustomerID'] = df['CustomerID'].astype(int)
    df['TotalPrice'] = df['Quantity'] * df['UnitPrice']
    df['InvoiceDate'] = pd.to_datetime(df['InvoiceDate'])
    df['Year'] = df['InvoiceDate'].dt.year
    df['Month'] = df['InvoiceDate'].dt.month
    df['MonthName'] = df['InvoiceDate'].dt.month_name()
    df['DayOfWeek'] = df['InvoiceDate'].dt.day_name()
    df['Hour'] = df['InvoiceDate'].dt.hour
    
    return df

@st.cache_data
def calculate_rfm(df):
    """Calculate RFM scores and segments"""
    snapshot_date = df['InvoiceDate'].max() + pd.Timedelta(days=1)
    
    rfm = df.groupby('CustomerID').agg({
        'InvoiceDate': lambda x: (snapshot_date - x.max()).days,
        'InvoiceNo': 'nunique',
        'TotalPrice': 'sum'
    }).reset_index()
    
    rfm.columns = ['CustomerID', 'Recency', 'Frequency', 'Monetary']
    
    rfm['R_Score'] = pd.qcut(rfm['Recency'], q=5, labels=[5, 4, 3, 2, 1]).astype(int)
    rfm['F_Score'] = pd.qcut(rfm['Frequency'].rank(method='first'), q=5, labels=[1, 2, 3, 4, 5]).astype(int)
    rfm['M_Score'] = pd.qcut(rfm['Monetary'].rank(method='first'), q=5, labels=[1, 2, 3, 4, 5]).astype(int)
    
    def segment_customer(row):
        r, f, m = row['R_Score'], row['F_Score'], row['M_Score']
        if r >= 4 and f >= 4 and m >= 4:
            return 'Champions'
        elif r >= 3 and f >= 3 and m >= 3:
            return 'Loyal Customers'
        elif r >= 4 and f <= 2:
            return 'New Customers'
        elif r >= 3 and f >= 1 and m >= 2:
            return 'Potential Loyalists'
        elif r <= 2 and f >= 3 and m >= 3:
            return 'At Risk'
        elif r <= 2 and f >= 4 and m >= 4:
            return 'Cant Lose Them'
        elif r <= 2 and f <= 2:
            return 'Hibernating'
        else:
            return 'Need Attention'
    
    rfm['Segment'] = rfm.apply(segment_customer, axis=1)
    
    return rfm

df = load_data()
rfm = calculate_rfm(df)

st.sidebar.title("📊 Analytics Dashboard")
st.sidebar.markdown("---")

page = st.sidebar.radio(
    "Navigate to:",
    ["🏠 Executive Summary", "👥 Customer Segments", "📈 Sales Analysis", 
     "🌍 Geographic View", "📦 Product Analysis"]
)

countries = ['All'] + sorted(df['Country'].unique().tolist())
selected_country = st.sidebar.selectbox("Filter by Country", countries)

if selected_country != 'All':
    df_filtered = df[df['Country'] == selected_country]
else:
    df_filtered = df

st.sidebar.markdown("---")
st.sidebar.markdown("### 📅 Data Period")
st.sidebar.write(f"**From:** {df['InvoiceDate'].min().date()}")
st.sidebar.write(f"**To:** {df['InvoiceDate'].max().date()}")

if page == "🏠 Executive Summary":
    st.title("🏠 Executive Summary")
    st.markdown("### Key Performance Indicators")
    
    col1, col2, col3, col4 = st.columns(4)
    
    total_revenue = df_filtered['TotalPrice'].sum()
    total_customers = df_filtered['CustomerID'].nunique()
    total_orders = df_filtered['InvoiceNo'].nunique()
    avg_order_value = total_revenue / total_orders
    
    col1.metric("Total Revenue", f"£{total_revenue:,.0f}")
    col2.metric("Total Customers", f"{total_customers:,}")
    col3.metric("Total Orders", f"{total_orders:,}")
    col4.metric("Avg Order Value", f"£{avg_order_value:.2f}")
    
    st.markdown("---")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📈 Monthly Revenue Trend")
        monthly = df_filtered.groupby(df_filtered['InvoiceDate'].dt.to_period('M'))['TotalPrice'].sum().reset_index()
        monthly.columns = ['Month', 'Revenue']
        monthly['Month'] = monthly['Month'].astype(str)
        
        fig = px.bar(monthly, x='Month', y='Revenue', 
                     color='Revenue', color_continuous_scale='Blues')
        fig.update_layout(height=350, showlegend=False)
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("👥 Customer Segment Distribution")
        segment_counts = rfm['Segment'].value_counts()
        
        fig = px.pie(values=segment_counts.values, names=segment_counts.index,
                     hole=0.4, color_discrete_sequence=px.colors.qualitative.Set2)
        fig.update_layout(height=350)
        st.plotly_chart(fig, use_container_width=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("🌍 Top 10 Markets")
        country_revenue = df_filtered.groupby('Country')['TotalPrice'].sum().sort_values(ascending=True).tail(10)
        
        fig = px.bar(x=country_revenue.values, y=country_revenue.index, orientation='h',
                     color=country_revenue.values, color_continuous_scale='Greens')
        fig.update_layout(height=350, showlegend=False, yaxis_title='', xaxis_title='Revenue (£)')
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("⏰ Sales by Hour of Day")
        hourly = df_filtered.groupby('Hour')['TotalPrice'].sum()
        
        fig = px.area(x=hourly.index, y=hourly.values)
        fig.update_traces(fill='tozeroy', line_color='steelblue')
        fig.update_layout(height=350, xaxis_title='Hour', yaxis_title='Revenue (£)')
        st.plotly_chart(fig, use_container_width=True)

elif page == "👥 Customer Segments":
    st.title("👥 Customer Segmentation Analysis")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Segment Distribution")
        segment_stats = rfm.groupby('Segment').agg({
            'CustomerID': 'count',
            'Monetary': 'sum'
        }).reset_index()
        segment_stats.columns = ['Segment', 'Customers', 'Revenue']
        
        fig = make_subplots(rows=1, cols=2, specs=[[{'type': 'pie'}, {'type': 'pie'}]],
                           subplot_titles=['By Customers', 'By Revenue'])
        
        fig.add_trace(go.Pie(labels=segment_stats['Segment'], values=segment_stats['Customers'],
                            textinfo='percent', hole=0.4), row=1, col=1)
        fig.add_trace(go.Pie(labels=segment_stats['Segment'], values=segment_stats['Revenue'],
                            textinfo='percent', hole=0.4), row=1, col=2)
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("Segment Performance")
        segment_perf = rfm.groupby('Segment').agg({
            'CustomerID': 'count',
            'Recency': 'mean',
            'Frequency': 'mean',
            'Monetary': 'mean'
        }).round(1)
        segment_perf.columns = ['Count', 'Avg Recency', 'Avg Frequency', 'Avg Monetary']
        st.dataframe(segment_perf.sort_values('Avg Monetary', ascending=False), 
                    use_container_width=True)
    
    st.markdown("---")
    st.subheader("RFM Scatter Analysis")
    
    selected_segment = st.multiselect("Select Segments", rfm['Segment'].unique(), 
                                       default=rfm['Segment'].unique()[:3])
    
    rfm_filtered = rfm[rfm['Segment'].isin(selected_segment)]
    
    fig = px.scatter(rfm_filtered, x='Recency', y='Frequency', size='Monetary',
                     color='Segment', hover_data=['CustomerID', 'Monetary'],
                     title='Customer Distribution (Size = Monetary Value)')
    fig.update_layout(height=500)
    st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    st.subheader("📋 Segment Strategies")
    
    strategies = {
        'Champions': ('🏆', 'VIP treatment, early access, referral program', 'steelblue'),
        'Loyal Customers': ('💎', 'Loyalty rewards, cross-sell, exclusive offers', 'green'),
        'Potential Loyalists': ('🌱', 'Nurture campaigns, personalized recommendations', 'orange'),
        'New Customers': ('🆕', 'Welcome series, onboarding support', 'purple'),
        'At Risk': ('⚠️', 'Win-back campaigns, special offers, feedback surveys', 'red'),
        'Hibernating': ('😴', 'Reactivation attempt, last-chance offers', 'gray'),
        'Need Attention': ('👀', 'Personalized engagement, special occasion offers', 'brown'),
        'Cant Lose Them': ('🚨', 'Personal outreach, exclusive VIP offers', 'darkred')
    }
    
    cols = st.columns(4)
    for i, (segment, (emoji, strategy, color)) in enumerate(strategies.items()):
        if segment in rfm['Segment'].values:
            with cols[i % 4]:
                count = rfm[rfm['Segment'] == segment].shape[0]
                st.markdown(f"**{emoji} {segment}**")
                st.caption(f"{count} customers")
                st.markdown(f"*{strategy}*")

elif page == "📈 Sales Analysis":
    st.title("📈 Sales Analysis")
    
    tab1, tab2, tab3 = st.tabs(["📅 Trends", "📊 Patterns", "🔮 Insights"])
    
    with tab1:
        st.subheader("Revenue Trends")
        
        time_granularity = st.radio("Time Granularity", ['Daily', 'Weekly', 'Monthly'], horizontal=True)
        
        if time_granularity == 'Daily':
            trend = df_filtered.groupby(df_filtered['InvoiceDate'].dt.date)['TotalPrice'].sum().reset_index()
        elif time_granularity == 'Weekly':
            trend = df_filtered.groupby(df_filtered['InvoiceDate'].dt.to_period('W'))['TotalPrice'].sum().reset_index()
            trend['InvoiceDate'] = trend['InvoiceDate'].astype(str)
        else:
            trend = df_filtered.groupby(df_filtered['InvoiceDate'].dt.to_period('M'))['TotalPrice'].sum().reset_index()
            trend['InvoiceDate'] = trend['InvoiceDate'].astype(str)
        
        trend.columns = ['Date', 'Revenue']
        
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=trend['Date'], y=trend['Revenue'], mode='lines+markers',
                                 line=dict(color='steelblue'), name='Revenue'))
        
        if len(trend) > 7:
            trend['MA7'] = trend['Revenue'].rolling(7).mean()
            fig.add_trace(go.Scatter(x=trend['Date'], y=trend['MA7'], mode='lines',
                                     line=dict(color='red', dash='dash'), name='7-period MA'))
        
        fig.update_layout(height=400, title=f'{time_granularity} Revenue')
        st.plotly_chart(fig, use_container_width=True)
    
    with tab2:
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Sales by Day of Week")
            dow_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
            dow_sales = df_filtered.groupby('DayOfWeek')['TotalPrice'].sum().reindex(dow_order)
            
            fig = px.bar(x=dow_sales.index, y=dow_sales.values, 
                        color=dow_sales.values, color_continuous_scale='Blues')
            fig.update_layout(height=350, showlegend=False)
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            st.subheader("Sales by Month")
            monthly_sales = df_filtered.groupby('Month')['TotalPrice'].sum()
            
            fig = px.bar(x=monthly_sales.index, y=monthly_sales.values,
                        color=monthly_sales.values, color_continuous_scale='Greens')
            fig.update_layout(height=350, showlegend=False, 
                            xaxis=dict(tickmode='array', tickvals=list(range(1, 13)),
                                      ticktext=['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun',
                                               'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']))
            st.plotly_chart(fig, use_container_width=True)
        
        st.subheader("Sales Heatmap: Day vs Hour")
        heatmap_data = df_filtered.groupby(['DayOfWeek', 'Hour'])['TotalPrice'].sum().unstack()
        heatmap_data = heatmap_data.reindex(dow_order)
        
        fig = px.imshow(heatmap_data, color_continuous_scale='YlOrRd', aspect='auto')
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)
    
    with tab3:
        st.subheader("📊 Key Insights")
        
        total_rev = df_filtered['TotalPrice'].sum()
        uk_rev = df_filtered[df_filtered['Country'] == 'United Kingdom']['TotalPrice'].sum()
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("UK Revenue Share", f"{uk_rev/total_rev*100:.1f}%")
            best_day = df_filtered.groupby('DayOfWeek')['TotalPrice'].sum().idxmax()
            st.metric("Best Day", best_day)
        
        with col2:
            best_hour = df_filtered.groupby('Hour')['TotalPrice'].sum().idxmax()
            st.metric("Peak Hour", f"{best_hour}:00")
            best_month = df_filtered.groupby('Month')['TotalPrice'].sum().idxmax()
            months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
            st.metric("Peak Month", months[best_month - 1])
        
        with col3:
            repeat_rate = (df_filtered.groupby('CustomerID')['InvoiceNo'].nunique() > 1).mean() * 100
            st.metric("Repeat Purchase Rate", f"{repeat_rate:.1f}%")
            items_per_order = df_filtered.groupby('InvoiceNo')['Quantity'].sum().mean()
            st.metric("Avg Items/Order", f"{items_per_order:.1f}")

elif page == "🌍 Geographic View":
    st.title("🌍 Geographic Analysis")
    
    country_stats = df_filtered.groupby('Country').agg({
        'TotalPrice': 'sum',
        'InvoiceNo': 'nunique',
        'CustomerID': 'nunique'
    }).reset_index()
    country_stats.columns = ['Country', 'Revenue', 'Orders', 'Customers']
    country_stats = country_stats.sort_values('Revenue', ascending=False)
    country_stats['AOV'] = country_stats['Revenue'] / country_stats['Orders']
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("Revenue by Country")
        top_n = st.slider("Show Top N Countries", 5, 20, 10)
        
        fig = px.bar(country_stats.head(top_n), x='Country', y='Revenue',
                     color='Revenue', color_continuous_scale='Blues',
                     text=country_stats.head(top_n)['Revenue'].apply(lambda x: f'£{x/1000:.0f}K'))
        fig.update_traces(textposition='outside')
        fig.update_layout(height=450)
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("Market Statistics")
        st.dataframe(country_stats[['Country', 'Revenue', 'Customers', 'AOV']].head(10).round(2),
                    use_container_width=True, hide_index=True)
    
    st.markdown("---")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Revenue Distribution (excl. UK)")
        non_uk = country_stats[country_stats['Country'] != 'United Kingdom'].head(8)
        fig = px.pie(non_uk, values='Revenue', names='Country', hole=0.4)
        fig.update_layout(height=350)
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("Avg Order Value by Country")
        top_aov = country_stats.nlargest(10, 'AOV')
        fig = px.bar(top_aov, x='Country', y='AOV', color='AOV', color_continuous_scale='Greens')
        fig.update_layout(height=350)
        st.plotly_chart(fig, use_container_width=True)

elif page == "📦 Product Analysis":
    st.title("📦 Product Analysis")
    
    product_stats = df_filtered.groupby(['StockCode', 'Description']).agg({
        'TotalPrice': 'sum',
        'Quantity': 'sum',
        'InvoiceNo': 'nunique'
    }).reset_index()
    product_stats.columns = ['StockCode', 'Description', 'Revenue', 'Quantity', 'Orders']
    product_stats = product_stats.sort_values('Revenue', ascending=False)
    
    col1, col2, col3 = st.columns(3)
    col1.metric("Total Products", f"{product_stats.shape[0]:,}")
    col2.metric("Top Product Revenue", f"£{product_stats['Revenue'].max():,.0f}")
    col3.metric("Avg Revenue/Product", f"£{product_stats['Revenue'].mean():,.0f}")
    
    st.markdown("---")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("🏆 Top 15 Products by Revenue")
        top_products = product_stats.head(15)
        
        fig = px.bar(top_products, x='Revenue', y='Description', orientation='h',
                     color='Revenue', color_continuous_scale='Blues')
        fig.update_layout(height=500, yaxis={'categoryorder': 'total ascending'})
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("📊 Pareto Analysis")
        product_stats['Cumulative'] = product_stats['Revenue'].cumsum()
        product_stats['Cumulative_Pct'] = product_stats['Cumulative'] / product_stats['Revenue'].sum() * 100
        
        pareto_80 = product_stats[product_stats['Cumulative_Pct'] <= 80].shape[0]
        total_products = product_stats.shape[0]
        
        st.info(f"**Pareto Principle**: Top {pareto_80} products ({pareto_80/total_products*100:.1f}%) generate 80% of revenue")
        
        pareto_display = product_stats.head(50)
        fig = make_subplots(specs=[[{"secondary_y": True}]])
        
        fig.add_trace(go.Bar(x=list(range(1, 51)), y=pareto_display['Revenue'].values,
                            name='Revenue'), secondary_y=False)
        fig.add_trace(go.Scatter(x=list(range(1, 51)), y=pareto_display['Cumulative_Pct'].values,
                                mode='lines', name='Cumulative %', line=dict(color='red')),
                     secondary_y=True)
        fig.add_hline(y=80, line_dash="dash", line_color="red", secondary_y=True)
        
        fig.update_layout(height=400, title='Product Revenue Pareto')
        fig.update_yaxes(title_text='Revenue', secondary_y=False)
        fig.update_yaxes(title_text='Cumulative %', secondary_y=True)
        st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    st.subheader("🔍 Product Search")
    
    search = st.text_input("Search products by description")
    if search:
        results = product_stats[product_stats['Description'].str.contains(search, case=False, na=False)]
        st.dataframe(results.head(20), use_container_width=True, hide_index=True)

st.sidebar.markdown("---")
st.sidebar.markdown("### 📥 Export Data")
if st.sidebar.button("Download RFM Data"):
    csv = rfm.to_csv(index=False)
    st.sidebar.download_button(
        label="📄 Download CSV",
        data=csv,
        file_name="customer_rfm_segments.csv",
        mime="text/csv"
    )

st.sidebar.markdown("---")
st.sidebar.caption("E-Commerce Customer Analytics Dashboard")
st.sidebar.caption("Built with Streamlit & Plotly")
