"""
E-commerce Business Analytics Dashboard

A professional Streamlit dashboard for analyzing e-commerce performance metrics
including revenue trends, product performance, geographic distribution, and
customer satisfaction.
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import warnings

warnings.filterwarnings('ignore')

# Import custom modules
from data_loader import load_raw_data, prepare_sales_data, get_date_range_label
import business_metrics as bm

# Page configuration
st.set_page_config(
    page_title="E-commerce Analytics Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Custom CSS for professional styling
st.markdown("""
    <style>
    /* Force light theme */
    .main {
        padding: 1rem 2rem;
        background-color: #f8f9fa;
    }

    body {
        background-color: #f8f9fa;
    }

    /* Ensure all text is dark */
    .main, .main * {
        color: #1f2937 !important;
    }

    /* Card styling */
    .metric-card {
        background-color: white;
        border: 1px solid #e0e0e0;
        border-radius: 8px;
        padding: 1.5rem;
        box-shadow: 0 2px 4px rgba(0,0,0,0.05);
        height: 100%;
    }

    /* KPI card styling */
    .kpi-card {
        background-color: white;
        border: 1px solid #e0e0e0;
        border-radius: 8px;
        padding: 1.25rem;
        box-shadow: 0 2px 4px rgba(0,0,0,0.05);
        height: 140px;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
    }

    .kpi-title {
        font-size: 0.875rem;
        color: #666;
        font-weight: 500;
        margin-bottom: 0.5rem;
    }

    .kpi-value {
        font-size: 1.75rem;
        font-weight: 700;
        color: #1f2937;
        margin-bottom: 0.5rem;
    }

    .kpi-trend {
        font-size: 0.875rem;
        font-weight: 600;
    }

    .trend-positive {
        color: #10b981;
    }

    .trend-negative {
        color: #ef4444;
    }

    /* Bottom card styling */
    .bottom-card {
        background-color: white;
        border: 1px solid #e0e0e0;
        border-radius: 8px;
        padding: 1.5rem;
        box-shadow: 0 2px 4px rgba(0,0,0,0.05);
        height: 160px;
        display: flex;
        flex-direction: column;
        justify-content: center;
        align-items: center;
        text-align: center;
    }

    .bottom-card-value {
        font-size: 2.5rem;
        font-weight: 700;
        color: #1f2937;
        margin-bottom: 0.5rem;
    }

    .bottom-card-label {
        font-size: 0.875rem;
        color: #666;
        font-weight: 500;
    }

    .bottom-card-trend {
        font-size: 0.875rem;
        font-weight: 600;
        margin-top: 0.5rem;
    }

    /* Header styling */
    .dashboard-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 2rem;
        padding-bottom: 1rem;
        border-bottom: 2px solid #e0e0e0;
    }

    .dashboard-title {
        font-size: 2rem;
        font-weight: 700;
        color: #1f2937;
    }

    /* Chart container styling */
    .chart-container {
        background-color: white;
        border: 1px solid #e0e0e0;
        border-radius: 8px;
        padding: 1rem;
        box-shadow: 0 2px 4px rgba(0,0,0,0.05);
        height: 400px;
    }

    /* Hide Streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}

    /* Streamlit metric styling override */
    [data-testid="stMetric"] {
        background-color: transparent;
        padding: 0;
    }

    [data-testid="stMetricValue"] {
        font-size: 1.75rem;
    }
    </style>
""", unsafe_allow_html=True)


@st.cache_data
def load_data():
    """Load raw data from CSV files."""
    return load_raw_data('ecommerce_data')


def format_currency(value):
    """Format currency values with K/M suffixes."""
    if value >= 1_000_000:
        return f"${value/1_000_000:.1f}M"
    elif value >= 1_000:
        return f"${value/1_000:.0f}K"
    else:
        return f"${value:.0f}"


def create_trend_indicator(current, previous):
    """Create trend indicator with arrow and percentage."""
    if previous == 0:
        return "", 0

    change = ((current - previous) / previous) * 100
    arrow = "↑" if change >= 0 else "↓"
    color_class = "trend-positive" if change >= 0 else "trend-negative"

    return f'<span class="{color_class}">{arrow} {abs(change):.2f}%</span>', change


def create_kpi_card(title, value, trend_html):
    """Create a KPI card with title, value, and trend."""
    return f"""
    <div class="kpi-card">
        <div class="kpi-title">{title}</div>
        <div class="kpi-value">{value}</div>
        <div class="kpi-trend">{trend_html}</div>
    </div>
    """


def create_bottom_card(value, label, trend_html=""):
    """Create a bottom card with large value and label."""
    trend_section = f'<div class="bottom-card-trend">{trend_html}</div>' if trend_html else ""
    return f"""
    <div class="bottom-card">
        <div class="bottom-card-value">{value}</div>
        <div class="bottom-card-label">{label}</div>
        {trend_section}
    </div>
    """


def main():
    # Load data
    raw_data = load_data()
    orders = raw_data['orders']
    order_items = raw_data['order_items']
    products = raw_data['products']
    customers = raw_data['customers']
    reviews = raw_data['reviews']

    # Header with title and date filters
    col_title, col_spacer, col_year, col_month = st.columns([2, 1, 1, 1])

    with col_title:
        st.markdown('<h1 class="dashboard-title">E-commerce Analytics Dashboard</h1>',
                   unsafe_allow_html=True)

    with col_year:
        # Get unique years from orders data
        orders['order_purchase_timestamp'] = pd.to_datetime(orders['order_purchase_timestamp'])
        orders['year'] = orders['order_purchase_timestamp'].dt.year
        available_years = sorted(orders['year'].unique(), reverse=True)

        # Default to 2023 if available
        default_year_index = 0
        if 2023 in available_years:
            default_year_index = available_years.index(2023)

        # Year filter
        analysis_year = st.selectbox(
            "Year",
            options=available_years,
            index=default_year_index,
            key="analysis_year"
        )

    with col_month:
        # Month filter
        month_options = ["All Year"] + [
            "January", "February", "March", "April", "May", "June",
            "July", "August", "September", "October", "November", "December"
        ]
        selected_month_name = st.selectbox(
            "Month",
            options=month_options,
            index=0,
            key="analysis_month"
        )

        # Convert month name to number
        if selected_month_name == "All Year":
            analysis_month = None
        else:
            analysis_month = month_options.index(selected_month_name)

        # Comparison year (previous year)
        comparison_year = analysis_year - 1

    st.markdown("<br>", unsafe_allow_html=True)

    # Prepare data for selected periods
    sales_data = prepare_sales_data(
        orders, order_items, products, customers, reviews,
        year=analysis_year,
        month=analysis_month,
        status_filter='delivered'
    )

    comparison_data = prepare_sales_data(
        orders, order_items, products, customers, reviews,
        year=comparison_year,
        month=analysis_month,
        status_filter='delivered'
    )

    # Calculate metrics
    total_revenue = bm.calculate_total_revenue(sales_data)
    total_orders = bm.calculate_total_orders(sales_data)
    avg_order_value = bm.calculate_average_order_value(sales_data)

    comparison_revenue = bm.calculate_total_revenue(comparison_data)
    comparison_orders = bm.calculate_total_orders(comparison_data)
    comparison_aov = bm.calculate_average_order_value(comparison_data)

    monthly_growth = bm.calculate_monthly_growth(sales_data)
    avg_monthly_growth = bm.calculate_average_monthly_growth(monthly_growth)

    # Create trend indicators
    revenue_trend, _ = create_trend_indicator(total_revenue, comparison_revenue)
    order_trend, _ = create_trend_indicator(total_orders, comparison_orders)
    aov_trend, _ = create_trend_indicator(avg_order_value, comparison_aov)

    # KPI Cards Row
    kpi_col1, kpi_col2, kpi_col3, kpi_col4 = st.columns(4)

    with kpi_col1:
        st.markdown(
            create_kpi_card(
                "Total Revenue",
                format_currency(total_revenue),
                revenue_trend
            ),
            unsafe_allow_html=True
        )

    with kpi_col2:
        monthly_growth_display = f"{avg_monthly_growth:+.2f}%"
        monthly_color = "trend-positive" if avg_monthly_growth >= 0 else "trend-negative"
        monthly_arrow = "↑" if avg_monthly_growth >= 0 else "↓"
        st.markdown(
            create_kpi_card(
                "Monthly Growth",
                monthly_growth_display,
                f'<span class="{monthly_color}">{monthly_arrow} Avg MoM</span>'
            ),
            unsafe_allow_html=True
        )

    with kpi_col3:
        st.markdown(
            create_kpi_card(
                "Average Order Value",
                format_currency(avg_order_value),
                aov_trend
            ),
            unsafe_allow_html=True
        )

    with kpi_col4:
        st.markdown(
            create_kpi_card(
                "Total Orders",
                f"{total_orders:,}",
                order_trend
            ),
            unsafe_allow_html=True
        )

    st.markdown("<br>", unsafe_allow_html=True)

    # Charts Grid (2x2)
    chart_row1_col1, chart_row1_col2 = st.columns(2)

    # Chart 1: Revenue Trend (Current vs Previous Period)
    with chart_row1_col1:
        monthly_trend_current = bm.get_monthly_revenue_trend(sales_data)
        monthly_trend_previous = bm.get_monthly_revenue_trend(comparison_data)

        month_names = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun',
                       'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']

        fig_revenue = go.Figure()

        # Previous period (dashed line)
        fig_revenue.add_trace(go.Scatter(
            x=[month_names[m-1] for m in monthly_trend_previous['month']],
            y=monthly_trend_previous['revenue'],
            name=f'{comparison_year}',
            line=dict(color='#94a3b8', width=2, dash='dash'),
            mode='lines+markers'
        ))

        # Current period (solid line)
        fig_revenue.add_trace(go.Scatter(
            x=[month_names[m-1] for m in monthly_trend_current['month']],
            y=monthly_trend_current['revenue'],
            name=f'{analysis_year}',
            line=dict(color='#2E86AB', width=3),
            mode='lines+markers',
            marker=dict(size=8)
        ))

        fig_revenue.update_layout(
            title=f"Revenue Trend - {analysis_year} vs {comparison_year}",
            xaxis_title="Month",
            yaxis_title="Revenue",
            height=400,
            hovermode='x unified',
            plot_bgcolor='white',
            paper_bgcolor='white',
            xaxis=dict(showgrid=True, gridcolor='#f0f0f0'),
            yaxis=dict(
                showgrid=True,
                gridcolor='#f0f0f0',
                tickformat='$,.0s'
            ),
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=1.02,
                xanchor="right",
                x=1
            ),
            margin=dict(l=40, r=40, t=60, b=40)
        )

        st.plotly_chart(fig_revenue, width='stretch')

    # Chart 2: Top 10 Categories
    with chart_row1_col2:
        category_revenue = bm.get_revenue_by_category(sales_data)
        top_categories = category_revenue.head(10).sort_values('revenue', ascending=True)

        # Create blue gradient
        max_revenue = top_categories['revenue'].max()
        colors = [f'rgba(46, 134, 171, {0.3 + 0.7 * (rev/max_revenue)})'
                  for rev in top_categories['revenue']]

        fig_categories = go.Figure()

        fig_categories.add_trace(go.Bar(
            x=top_categories['revenue'],
            y=top_categories['category'],
            orientation='h',
            marker=dict(color=colors),
            text=[format_currency(v) for v in top_categories['revenue']],
            textposition='outside',
            hovertemplate='<b>%{y}</b><br>Revenue: $%{x:,.0f}<extra></extra>'
        ))

        fig_categories.update_layout(
            title=f"Top 10 Product Categories - {analysis_year}",
            xaxis_title="Revenue",
            yaxis_title="",
            height=400,
            plot_bgcolor='white',
            paper_bgcolor='white',
            xaxis=dict(
                showgrid=True,
                gridcolor='#f0f0f0',
                tickformat='$,.0s'
            ),
            yaxis=dict(showgrid=False),
            margin=dict(l=40, r=40, t=60, b=40)
        )

        st.plotly_chart(fig_categories, width='stretch')

    # Chart Row 2
    chart_row2_col1, chart_row2_col2 = st.columns(2)

    # Chart 3: Revenue by State (Choropleth Map)
    with chart_row2_col1:
        state_revenue = bm.get_revenue_by_state(sales_data)

        fig_map = px.choropleth(
            state_revenue,
            locations='state',
            locationmode='USA-states',
            color='revenue',
            scope='usa',
            title=f'Revenue by State - {analysis_year}',
            labels={'revenue': 'Revenue', 'state': 'State'},
            color_continuous_scale='Blues'
        )

        fig_map.update_layout(
            height=400,
            geo=dict(bgcolor='white'),
            paper_bgcolor='white',
            margin=dict(l=0, r=0, t=40, b=0)
        )

        st.plotly_chart(fig_map, width='stretch')

    # Chart 4: Review Score by Delivery Time
    with chart_row2_col2:
        review_by_delivery = bm.get_review_by_delivery_time(sales_data)
        review_by_delivery_filtered = review_by_delivery[
            review_by_delivery['delivery_category'] != 'Unknown'
        ]

        fig_delivery = go.Figure()

        fig_delivery.add_trace(go.Bar(
            x=review_by_delivery_filtered['delivery_category'],
            y=review_by_delivery_filtered['avg_review_score'],
            marker=dict(color='#2E86AB'),
            text=[f"{score:.2f}" for score in review_by_delivery_filtered['avg_review_score']],
            textposition='outside',
            hovertemplate='<b>%{x}</b><br>Avg Review: %{y:.2f}<extra></extra>'
        ))

        fig_delivery.update_layout(
            title=f"Customer Satisfaction vs Delivery Time - {analysis_year}",
            xaxis_title="Delivery Time",
            yaxis_title="Average Review Score",
            height=400,
            plot_bgcolor='white',
            paper_bgcolor='white',
            xaxis=dict(showgrid=False),
            yaxis=dict(
                showgrid=True,
                gridcolor='#f0f0f0',
                range=[0, 5]
            ),
            margin=dict(l=40, r=40, t=60, b=40)
        )

        st.plotly_chart(fig_delivery, width='stretch')

    st.markdown("<br>", unsafe_allow_html=True)

    # Bottom Row - 2 Cards
    bottom_col1, bottom_col2 = st.columns(2)

    with bottom_col1:
        # Average Delivery Time with trend
        avg_delivery_time = bm.calculate_average_delivery_time(sales_data)
        comparison_delivery_time = bm.calculate_average_delivery_time(comparison_data)
        delivery_trend, _ = create_trend_indicator(avg_delivery_time, comparison_delivery_time)

        st.markdown(
            create_bottom_card(
                f"{avg_delivery_time:.1f} days",
                "Average Delivery Time",
                delivery_trend
            ),
            unsafe_allow_html=True
        )

    with bottom_col2:
        # Review Score with stars
        avg_review_score = bm.calculate_average_review_score(sales_data)
        stars = "★" * int(round(avg_review_score))

        st.markdown(
            create_bottom_card(
                f"{avg_review_score:.2f} {stars}",
                "Average Review Score",
                ""
            ),
            unsafe_allow_html=True
        )


if __name__ == "__main__":
    main()
