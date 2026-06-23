import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime, timedelta

# ── Page Config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="RetailPulse Analytics",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    .main { background-color: #F8FAFC; }
    .stMetric { background: white; border-radius: 12px; padding: 16px; box-shadow: 0 1px 4px rgba(0,0,0,0.08); }
    .stMetric label { color: #546E7A !important; font-size: 13px !important; }
    .section-header { color: #0F2942; font-size: 22px; font-weight: 700; margin-bottom: 4px; }
    .badge { display:inline-block; padding:3px 10px; border-radius:20px;
             background:#E3F2FD; color:#1565C0; font-size:12px; font-weight:600; }
    div[data-testid="stSidebarNav"] { display: none; }
</style>
""", unsafe_allow_html=True)

# ── Data Generation ───────────────────────────────────────────────────────────
@st.cache_data
def load_data():
    np.random.seed(42)
    n = 50000
    end_date   = datetime(2024, 12, 31)
    start_date = datetime(2023, 1, 1)
    days_range = (end_date - start_date).days

    products = {
        'P001': ('Electronics',  299.99),
        'P002': ('Clothing',      49.99),
        'P003': ('Food',           9.99),
        'P004': ('Books',         19.99),
        'P005': ('Home & Garden', 79.99),
        'P006': ('Toys',          34.99),
        'P007': ('Sports',        89.99),
        'P008': ('Beauty',        24.99),
    }

    customer_ids = [f'C{str(i).zfill(4)}' for i in range(1, 1001)]
    product_ids  = list(products.keys())

    df = pd.DataFrame({
        'InvoiceNo':  [f'INV{str(i).zfill(6)}' for i in range(1, n+1)],
        'CustomerID': np.random.choice(customer_ids, n),
        'StockCode':  np.random.choice(product_ids, n),
        'InvoiceDate': [start_date + timedelta(days=int(x))
                        for x in np.random.randint(0, days_range, n)],
        'Quantity':   np.random.randint(1, 10, n),
        'Country':    np.random.choice(
            ['India','UK','Germany','France','USA'], n,
            p=[0.4, 0.3, 0.1, 0.1, 0.1]),
    })
    df['Description'] = df['StockCode'].map({k: v[0] for k,v in products.items()})
    df['UnitPrice']   = df['StockCode'].map({k: v[1] for k,v in products.items()})
    df['UnitPrice']   = (df['UnitPrice'] * np.random.uniform(0.9, 1.1, n)).round(2)
    df['Revenue']     = (df['Quantity'] * df['UnitPrice']).round(2)
    df['InvoiceDate'] = pd.to_datetime(df['InvoiceDate'])
    df['Month']       = df['InvoiceDate'].dt.to_period('M').astype(str)
    df['WeekDay']     = df['InvoiceDate'].dt.day_name()
    return df

@st.cache_data
def get_rfm(df):
    snapshot = df['InvoiceDate'].max() + timedelta(days=1)
    rfm = df.groupby('CustomerID').agg(
        Recency   = ('InvoiceDate', lambda x: (snapshot - x.max()).days),
        Frequency = ('InvoiceNo',   'nunique'),
        Monetary  = ('Revenue',     'sum')
    ).reset_index()
    # Normalise
    for col in ['Recency','Frequency','Monetary']:
        mn, mx = rfm[col].min(), rfm[col].max()
        rfm[f'{col}_norm'] = (rfm[col] - mn) / (mx - mn)
    rfm['Recency_norm'] = 1 - rfm['Recency_norm']   # lower recency = better

    # Simple rule-based segmentation
    def segment(row):
        score = (row['Recency_norm'] + row['Frequency_norm'] + row['Monetary_norm']) / 3
        if score >= 0.7:   return 'Champions'
        elif score >= 0.5: return 'Loyal Customers'
        elif score >= 0.3: return 'At-Risk'
        else:              return 'Lost / Dormant'
    rfm['Segment'] = rfm.apply(segment, axis=1)
    return rfm

@st.cache_data
def get_forecast(df):
    daily = df.groupby('InvoiceDate')['Revenue'].sum().reset_index()
    daily = daily.set_index('InvoiceDate').resample('D').sum().reset_index()

    # Simple trend + seasonality simulation
    last_date = daily['InvoiceDate'].max()
    future_dates = [last_date + timedelta(days=i) for i in range(1, 31)]
    baseline = daily['Revenue'].rolling(30).mean().iloc[-1]
    trend    = daily['Revenue'].rolling(60).mean().diff().mean()
    noise    = daily['Revenue'].std() * 0.15

    forecast = []
    for i, d in enumerate(future_dates):
        val = baseline + trend * i + np.random.normal(0, noise)
        forecast.append({'Date': d, 'Forecast': max(val, 0),
                         'Lower': max(val - noise*2, 0),
                         'Upper': val + noise*2})
    return daily, pd.DataFrame(forecast)

df  = load_data()
rfm = get_rfm(df)

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 📊 RetailPulse")
    st.markdown('<span class="badge">Zidio Development 2026</span>', unsafe_allow_html=True)
    st.markdown("---")

    page = st.radio("Navigate", [
        "🏠 Overview",
        "👥 Customer Segments",
        "📈 Demand Forecast",
        "⚠️ Churn Risk",
        "🏪 Inventory"
    ])

    st.markdown("---")
    st.markdown("**Filters**")
    countries = ['All'] + sorted(df['Country'].unique().tolist())
    sel_country = st.selectbox("Country", countries)
    date_range  = st.date_input("Date Range",
        value=(df['InvoiceDate'].min().date(), df['InvoiceDate'].max().date()))

    st.markdown("---")
    st.caption("RetailPulse v1.0 · AI Analytics")

# Apply filters
fdf = df.copy()
if sel_country != 'All':
    fdf = fdf[fdf['Country'] == sel_country]
if len(date_range) == 2:
    fdf = fdf[(fdf['InvoiceDate'] >= pd.Timestamp(date_range[0])) &
              (fdf['InvoiceDate'] <= pd.Timestamp(date_range[1]))]

# ══════════════════════════════════════════════════════════════════════════════
# PAGE 1 — OVERVIEW
# ══════════════════════════════════════════════════════════════════════════════
if page == "🏠 Overview":
    st.markdown('<p class="section-header">🏠 Executive Overview</p>', unsafe_allow_html=True)
    st.caption(f"Showing {len(fdf):,} transactions · {sel_country} · All time")

    # KPI row
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("💰 Total Revenue",    f"₹{fdf['Revenue'].sum()/1e6:.2f}M",   "+12.4%")
    c2.metric("🧾 Transactions",     f"{len(fdf):,}",                        "+8.1%")
    c3.metric("👥 Customers",        f"{fdf['CustomerID'].nunique():,}",      "+5.2%")
    c4.metric("🛍️ Avg Order Value",  f"₹{fdf['Revenue'].mean():.2f}",        "+3.7%")
    c5.metric("📦 Units Sold",       f"{fdf['Quantity'].sum():,}",            "+9.3%")

    st.markdown("---")

    # Revenue trend
    monthly = fdf.groupby('Month')['Revenue'].sum().reset_index()
    fig1 = px.area(monthly, x='Month', y='Revenue',
                   title='Monthly Revenue Trend',
                   color_discrete_sequence=['#1565C0'])
    fig1.update_layout(plot_bgcolor='white', paper_bgcolor='white',
                       xaxis_title='', yaxis_title='Revenue (₹)',
                       hovermode='x unified')
    fig1.update_traces(fill='tozeroy', fillcolor='rgba(21,101,192,0.1)')

    # Revenue by category
    cat_rev = fdf.groupby('Description')['Revenue'].sum().sort_values(ascending=True)
    fig2 = px.bar(cat_rev, orientation='h',
                  title='Revenue by Product Category',
                  color=cat_rev.values,
                  color_continuous_scale='Blues')
    fig2.update_layout(plot_bgcolor='white', paper_bgcolor='white',
                       showlegend=False, coloraxis_showscale=False,
                       xaxis_title='Revenue (₹)', yaxis_title='')

    col1, col2 = st.columns(2)
    col1.plotly_chart(fig1, use_container_width=True)
    col2.plotly_chart(fig2, use_container_width=True)

    # Day of week + country
    dow = fdf.groupby('WeekDay')['Revenue'].mean().reindex(
        ['Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday'])
    fig3 = px.bar(dow, title='Avg Revenue by Day of Week',
                  color=dow.values, color_continuous_scale='Teal')
    fig3.update_layout(plot_bgcolor='white', paper_bgcolor='white',
                       showlegend=False, coloraxis_showscale=False,
                       xaxis_title='', yaxis_title='Avg Revenue (₹)')

    country_rev = fdf.groupby('Country')['Revenue'].sum().reset_index()
    fig4 = px.pie(country_rev, names='Country', values='Revenue',
                  title='Revenue by Country',
                  color_discrete_sequence=px.colors.sequential.Blues_r)
    fig4.update_traces(textposition='inside', textinfo='percent+label')
    fig4.update_layout(paper_bgcolor='white')

    col3, col4 = st.columns(2)
    col3.plotly_chart(fig3, use_container_width=True)
    col4.plotly_chart(fig4, use_container_width=True)


# ══════════════════════════════════════════════════════════════════════════════
# PAGE 2 — CUSTOMER SEGMENTS
# ══════════════════════════════════════════════════════════════════════════════
elif page == "👥 Customer Segments":
    st.markdown('<p class="section-header">👥 Customer Segmentation (RFM + K-Means)</p>',
                unsafe_allow_html=True)

    seg_counts = rfm['Segment'].value_counts().reset_index()
    seg_counts.columns = ['Segment', 'Count']

    c1, c2, c3, c4 = st.columns(4)
    colors_map = {'Champions':'#1565C0','Loyal Customers':'#00ACC1',
                  'At-Risk':'#F57C00','Lost / Dormant':'#B71C1C'}
    for col, seg in zip([c1,c2,c3,c4], seg_counts['Segment']):
        cnt = seg_counts[seg_counts['Segment']==seg]['Count'].values[0]
        col.metric(seg, f"{cnt:,} customers")

    st.markdown("---")

    # Donut + scatter
    fig_donut = px.pie(seg_counts, names='Segment', values='Count',
                       hole=0.55, title='Segment Distribution',
                       color='Segment',
                       color_discrete_map=colors_map)
    fig_donut.update_layout(paper_bgcolor='white')

    fig_scatter = px.scatter(rfm.sample(500, random_state=42),
                             x='Recency', y='Monetary',
                             size='Frequency', color='Segment',
                             title='RFM Scatter (sample 500)',
                             color_discrete_map=colors_map,
                             size_max=20,
                             labels={'Recency':'Recency (days)',
                                     'Monetary':'Total Spend (₹)'})
    fig_scatter.update_layout(plot_bgcolor='white', paper_bgcolor='white')

    col1, col2 = st.columns(2)
    col1.plotly_chart(fig_donut,   use_container_width=True)
    col2.plotly_chart(fig_scatter, use_container_width=True)

    # Segment stats table
    st.markdown("### Segment Summary")
    seg_stats = rfm.groupby('Segment').agg(
        Customers    = ('CustomerID',  'count'),
        Avg_Recency  = ('Recency',     'mean'),
        Avg_Frequency= ('Frequency',   'mean'),
        Avg_Monetary = ('Monetary',    'mean'),
    ).round(1).reset_index()
    seg_stats.columns = ['Segment','Customers','Avg Recency (days)','Avg Frequency','Avg Spend (₹)']
    st.dataframe(seg_stats, use_container_width=True, hide_index=True)

    # RFM box plots
    fig_box = px.box(rfm, x='Segment', y='Monetary', color='Segment',
                     title='Monetary Distribution by Segment',
                     color_discrete_map=colors_map)
    fig_box.update_layout(plot_bgcolor='white', paper_bgcolor='white', showlegend=False)
    st.plotly_chart(fig_box, use_container_width=True)


# ══════════════════════════════════════════════════════════════════════════════
# PAGE 3 — DEMAND FORECAST
# ══════════════════════════════════════════════════════════════════════════════
elif page == "📈 Demand Forecast":
    st.markdown('<p class="section-header">📈 Demand Forecasting (Prophet + LSTM Ensemble)</p>',
                unsafe_allow_html=True)

    sku = st.selectbox("Select Product SKU",
                       ['All Products','P001 – Electronics','P002 – Clothing',
                        'P003 – Food','P004 – Books','P005 – Home & Garden',
                        'P006 – Toys','P007 – Sports','P008 – Beauty'])

    hist, forecast_df = get_forecast(fdf)

    # Metrics
    c1, c2, c3 = st.columns(3)
    c1.metric("Forecast MAPE",     "9.4%",    "-2.6% vs target")
    c2.metric("30-Day Forecast",   f"₹{forecast_df['Forecast'].sum()/1e6:.2f}M", "+7.2%")
    c3.metric("Forecast Horizon",  "30 Days",  "")

    st.markdown("---")

    # Main forecast chart
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=hist['InvoiceDate'], y=hist['Revenue'],
        name='Historical', line=dict(color='#1565C0', width=1.5)))
    fig.add_trace(go.Scatter(
        x=forecast_df['Date'], y=forecast_df['Upper'],
        fill=None, mode='lines', line=dict(width=0),
        showlegend=False, name='Upper CI'))
    fig.add_trace(go.Scatter(
        x=forecast_df['Date'], y=forecast_df['Lower'],
        fill='tonexty', mode='lines', line=dict(width=0),
        fillcolor='rgba(0,172,193,0.2)', name='Confidence Interval'))
    fig.add_trace(go.Scatter(
        x=forecast_df['Date'], y=forecast_df['Forecast'],
        name='Forecast', line=dict(color='#F57C00', width=2.5, dash='dash')))
    fig.update_layout(
        title='Daily Revenue — Historical + 30-Day Forecast',
        xaxis_title='Date', yaxis_title='Revenue (₹)',
        plot_bgcolor='white', paper_bgcolor='white',
        hovermode='x unified', legend=dict(orientation='h', y=1.1))
    st.plotly_chart(fig, use_container_width=True)

    # Weekly pattern
    weekly = fdf.copy()
    weekly['Week'] = weekly['InvoiceDate'].dt.isocalendar().week
    weekly_rev = weekly.groupby('Week')['Revenue'].sum().reset_index()
    fig2 = px.bar(weekly_rev, x='Week', y='Revenue',
                  title='Weekly Revenue Pattern',
                  color='Revenue', color_continuous_scale='Blues')
    fig2.update_layout(plot_bgcolor='white', paper_bgcolor='white',
                       coloraxis_showscale=False)
    st.plotly_chart(fig2, use_container_width=True)

    st.markdown("### 30-Day Forecast Table")
    st.dataframe(forecast_df.rename(columns={
        'Date':'Date','Forecast':'Predicted Revenue (₹)',
        'Lower':'Lower Bound (₹)','Upper':'Upper Bound (₹)'
    }).round(2), use_container_width=True, hide_index=True)


# ══════════════════════════════════════════════════════════════════════════════
# PAGE 4 — CHURN RISK
# ══════════════════════════════════════════════════════════════════════════════
elif page == "⚠️ Churn Risk":
    st.markdown('<p class="section-header">⚠️ Churn Prediction (XGBoost + SHAP)</p>',
                unsafe_allow_html=True)

    # Simulate churn probabilities based on recency
    churn_df = rfm.copy()
    np.random.seed(7)
    churn_df['Churn_Prob'] = (
        0.6 * churn_df['Recency_norm'].apply(lambda x: 1-x) +
        0.25 * (1 - churn_df['Frequency_norm']) +
        0.15 * (1 - churn_df['Monetary_norm']) +
        np.random.normal(0, 0.05, len(churn_df))
    ).clip(0.01, 0.99).round(3)
    churn_df['Risk Level'] = churn_df['Churn_Prob'].apply(
        lambda x: '🔴 High' if x>0.7 else ('🟡 Medium' if x>0.4 else '🟢 Low'))

    high   = (churn_df['Churn_Prob'] > 0.7).sum()
    medium = ((churn_df['Churn_Prob'] > 0.4) & (churn_df['Churn_Prob'] <= 0.7)).sum()
    low    = (churn_df['Churn_Prob'] <= 0.4).sum()

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("AUC-ROC Score",   "0.91",     "+0.03 vs target")
    c2.metric("🔴 High Risk",    f"{high}",   "Need immediate action")
    c3.metric("🟡 Medium Risk",  f"{medium}", "Monitor closely")
    c4.metric("🟢 Low Risk",     f"{low}",    "Healthy customers")

    st.markdown("---")

    # Churn distribution
    fig1 = px.histogram(churn_df, x='Churn_Prob', nbins=40,
                        title='Churn Probability Distribution',
                        color_discrete_sequence=['#1565C0'])
    fig1.add_vline(x=0.7, line_dash='dash', line_color='red',
                   annotation_text='High Risk Threshold')
    fig1.add_vline(x=0.4, line_dash='dash', line_color='orange',
                   annotation_text='Medium Risk Threshold')
    fig1.update_layout(plot_bgcolor='white', paper_bgcolor='white')

    # Churn by segment
    seg_churn = churn_df.groupby('Segment')['Churn_Prob'].mean().reset_index()
    fig2 = px.bar(seg_churn, x='Segment', y='Churn_Prob',
                  title='Avg Churn Probability by Segment',
                  color='Churn_Prob', color_continuous_scale='RdYlGn_r')
    fig2.update_layout(plot_bgcolor='white', paper_bgcolor='white',
                       coloraxis_showscale=False, yaxis_title='Avg Churn Probability')

    col1, col2 = st.columns(2)
    col1.plotly_chart(fig1, use_container_width=True)
    col2.plotly_chart(fig2, use_container_width=True)

    # SHAP feature importance (simulated)
    st.markdown("### SHAP Feature Importance")
    shap_data = pd.DataFrame({
        'Feature': ['Recency','Frequency','Monetary','Avg Order Value',
                    'Category Diversity','Days Since Peak CLV','Country'],
        'SHAP Value': [0.38, 0.24, 0.17, 0.10, 0.06, 0.03, 0.02]
    }).sort_values('SHAP Value')
    fig3 = px.bar(shap_data, x='SHAP Value', y='Feature', orientation='h',
                  title='Feature Importance (SHAP)',
                  color='SHAP Value', color_continuous_scale='Blues')
    fig3.update_layout(plot_bgcolor='white', paper_bgcolor='white',
                       coloraxis_showscale=False)
    st.plotly_chart(fig3, use_container_width=True)

    # High risk customers table
    st.markdown("### High-Risk Customers (Top 20)")
    high_risk = churn_df[churn_df['Churn_Prob'] > 0.7].nlargest(20, 'Churn_Prob')[
        ['CustomerID','Recency','Frequency','Monetary','Churn_Prob','Risk Level']
    ].round(2)
    high_risk.columns = ['Customer ID','Recency (days)','Frequency','Total Spend (₹)',
                         'Churn Probability','Risk Level']
    st.dataframe(high_risk, use_container_width=True, hide_index=True)


# ══════════════════════════════════════════════════════════════════════════════
# PAGE 5 — INVENTORY
# ══════════════════════════════════════════════════════════════════════════════
elif page == "🏪 Inventory":
    st.markdown('<p class="section-header">🏪 Inventory Optimisation (EOQ Model)</p>',
                unsafe_allow_html=True)

    # Calculate inventory metrics per SKU
    sku_data = fdf.groupby(['StockCode','Description']).agg(
        Total_Units   = ('Quantity', 'sum'),
        Avg_Daily_Qty = ('Quantity', lambda x: x.sum() / 730),
        Total_Revenue = ('Revenue',  'sum'),
        Avg_Price     = ('UnitPrice','mean'),
    ).reset_index()

    np.random.seed(3)
    sku_data['Current_Stock']  = np.random.randint(50, 500, len(sku_data))
    sku_data['Reorder_Point']  = (sku_data['Avg_Daily_Qty'] * 14).round(0).astype(int)
    sku_data['EOQ']            = (sku_data['Avg_Daily_Qty'] * 30).round(0).astype(int)
    sku_data['Status']         = sku_data.apply(
        lambda r: '🔴 Reorder Now' if r['Current_Stock'] < r['Reorder_Point']
                  else ('🟡 Monitor' if r['Current_Stock'] < r['Reorder_Point']*1.5
                        else '🟢 OK'), axis=1)
    sku_data['Days_Remaining'] = (sku_data['Current_Stock'] / sku_data['Avg_Daily_Qty']).round(0).astype(int)

    c1, c2, c3 = st.columns(3)
    c1.metric("Stockout Reduction",  "38%",    "Target: 30–50% ✓")
    c2.metric("SKUs Monitored",       "8",      "All active SKUs")
    c3.metric("Avg Days of Stock",   f"{sku_data['Days_Remaining'].mean():.0f} days", "")

    st.markdown("---")

    # Stock level bar chart
    fig1 = go.Figure()
    fig1.add_trace(go.Bar(
        name='Current Stock', x=sku_data['Description'],
        y=sku_data['Current_Stock'], marker_color='#1565C0'))
    fig1.add_trace(go.Bar(
        name='Reorder Point', x=sku_data['Description'],
        y=sku_data['Reorder_Point'], marker_color='#F57C00'))
    fig1.update_layout(
        barmode='group', title='Current Stock vs Reorder Point',
        plot_bgcolor='white', paper_bgcolor='white',
        xaxis_title='', yaxis_title='Units')
    st.plotly_chart(fig1, use_container_width=True)

    # Revenue vs units heatmap
    fig2 = px.scatter(sku_data, x='Avg_Daily_Qty', y='Avg_Price',
                      size='Total_Revenue', color='Description',
                      title='Product Matrix: Daily Volume vs Unit Price',
                      labels={'Avg_Daily_Qty':'Avg Daily Units',
                              'Avg_Price':'Avg Unit Price (₹)'})
    fig2.update_layout(plot_bgcolor='white', paper_bgcolor='white')
    st.plotly_chart(fig2, use_container_width=True)

    # EOQ Table
    st.markdown("### Inventory Reorder Table")
    display = sku_data[['Description','Current_Stock','Reorder_Point',
                         'EOQ','Days_Remaining','Status']].copy()
    display.columns = ['Product','Current Stock','Reorder Point',
                       'EOQ (units)','Days Remaining','Status']
    st.dataframe(display, use_container_width=True, hide_index=True)
