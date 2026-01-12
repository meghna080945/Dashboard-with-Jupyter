"""
Business Metrics Module for E-commerce Analysis

This module contains functions to calculate key business metrics from
e-commerce sales data, including revenue, orders, customer satisfaction,
and operational performance indicators.
"""

import pandas as pd
import numpy as np
from typing import Dict, Optional, Tuple


def calculate_total_revenue(sales_data: pd.DataFrame) -> float:
    """
    Calculate total revenue from sales data.

    Parameters
    ----------
    sales_data : pd.DataFrame
        Sales dataframe with 'price' column

    Returns
    -------
    float
        Total revenue
    """
    return sales_data['price'].sum()


def calculate_revenue_growth(
    current_revenue: float,
    previous_revenue: float
) -> float:
    """
    Calculate revenue growth rate as a percentage.

    Parameters
    ----------
    current_revenue : float
        Revenue for current period
    previous_revenue : float
        Revenue for previous period

    Returns
    -------
    float
        Growth rate as percentage (e.g., 5.2 for 5.2% growth)
    """
    if previous_revenue == 0:
        return 0.0
    return ((current_revenue - previous_revenue) / previous_revenue) * 100


def calculate_monthly_growth(sales_data: pd.DataFrame) -> pd.Series:
    """
    Calculate month-over-month revenue growth.

    Parameters
    ----------
    sales_data : pd.DataFrame
        Sales dataframe with 'month' and 'price' columns

    Returns
    -------
    pd.Series
        Month-over-month growth percentages indexed by month
    """
    monthly_revenue = sales_data.groupby('month')['price'].sum()
    monthly_growth = monthly_revenue.pct_change() * 100
    return monthly_growth


def calculate_average_monthly_growth(monthly_growth: pd.Series) -> float:
    """
    Calculate average monthly growth rate.

    Parameters
    ----------
    monthly_growth : pd.Series
        Series of monthly growth rates

    Returns
    -------
    float
        Average monthly growth rate
    """
    return monthly_growth.mean()


def calculate_average_order_value(sales_data: pd.DataFrame) -> float:
    """
    Calculate average order value (AOV).

    Parameters
    ----------
    sales_data : pd.DataFrame
        Sales dataframe with 'order_id' and 'price' columns

    Returns
    -------
    float
        Average order value
    """
    order_totals = sales_data.groupby('order_id')['price'].sum()
    return order_totals.mean()


def calculate_total_orders(sales_data: pd.DataFrame) -> int:
    """
    Calculate total number of unique orders.

    Parameters
    ----------
    sales_data : pd.DataFrame
        Sales dataframe with 'order_id' column

    Returns
    -------
    int
        Total number of unique orders
    """
    return sales_data['order_id'].nunique()


def calculate_order_growth(
    current_orders: int,
    previous_orders: int
) -> float:
    """
    Calculate order volume growth rate as a percentage.

    Parameters
    ----------
    current_orders : int
        Number of orders in current period
    previous_orders : int
        Number of orders in previous period

    Returns
    -------
    float
        Growth rate as percentage
    """
    if previous_orders == 0:
        return 0.0
    return ((current_orders - previous_orders) / previous_orders) * 100


def get_revenue_by_category(sales_data: pd.DataFrame) -> pd.DataFrame:
    """
    Calculate revenue by product category.

    Parameters
    ----------
    sales_data : pd.DataFrame
        Sales dataframe with 'product_category_name' and 'price' columns

    Returns
    -------
    pd.DataFrame
        Revenue by category, sorted descending
    """
    category_revenue = (
        sales_data.groupby('product_category_name')['price']
        .sum()
        .sort_values(ascending=False)
        .reset_index()
    )
    category_revenue.columns = ['category', 'revenue']
    return category_revenue


def get_revenue_by_state(sales_data: pd.DataFrame) -> pd.DataFrame:
    """
    Calculate revenue by customer state.

    Parameters
    ----------
    sales_data : pd.DataFrame
        Sales dataframe with 'customer_state' and 'price' columns

    Returns
    -------
    pd.DataFrame
        Revenue by state, sorted descending
    """
    state_revenue = (
        sales_data.groupby('customer_state')['price']
        .sum()
        .sort_values(ascending=False)
        .reset_index()
    )
    state_revenue.columns = ['state', 'revenue']
    return state_revenue


def get_monthly_revenue_trend(sales_data: pd.DataFrame) -> pd.DataFrame:
    """
    Calculate monthly revenue trend.

    Parameters
    ----------
    sales_data : pd.DataFrame
        Sales dataframe with 'year', 'month', and 'price' columns

    Returns
    -------
    pd.DataFrame
        Monthly revenue with year and month columns
    """
    monthly_trend = (
        sales_data.groupby(['year', 'month'])['price']
        .sum()
        .reset_index()
    )
    monthly_trend.columns = ['year', 'month', 'revenue']
    return monthly_trend


def calculate_average_review_score(sales_data: pd.DataFrame) -> float:
    """
    Calculate average customer review score.

    Parameters
    ----------
    sales_data : pd.DataFrame
        Sales dataframe with 'review_score' column

    Returns
    -------
    float
        Average review score
    """
    return sales_data['review_score'].mean()


def get_review_score_distribution(sales_data: pd.DataFrame) -> pd.DataFrame:
    """
    Calculate distribution of review scores.

    Parameters
    ----------
    sales_data : pd.DataFrame
        Sales dataframe with 'review_score' column

    Returns
    -------
    pd.DataFrame
        Review score distribution with proportions
    """
    distribution = (
        sales_data['review_score']
        .value_counts(normalize=True)
        .sort_index()
        .reset_index()
    )
    distribution.columns = ['review_score', 'proportion']
    distribution['proportion'] = distribution['proportion'] * 100
    return distribution


def calculate_average_delivery_time(sales_data: pd.DataFrame) -> float:
    """
    Calculate average delivery time in days.

    Parameters
    ----------
    sales_data : pd.DataFrame
        Sales dataframe with 'delivery_days' column

    Returns
    -------
    float
        Average delivery time in days
    """
    return sales_data['delivery_days'].mean()


def get_review_by_delivery_time(sales_data: pd.DataFrame) -> pd.DataFrame:
    """
    Calculate average review score by delivery time category.

    Parameters
    ----------
    sales_data : pd.DataFrame
        Sales dataframe with 'delivery_days' and 'review_score' columns

    Returns
    -------
    pd.DataFrame
        Average review score by delivery time category
    """
    from data_loader import categorize_delivery_time

    # Create a copy and categorize delivery time
    df = sales_data.copy()
    df['delivery_category'] = df['delivery_days'].apply(categorize_delivery_time)

    # Calculate average review score by category
    review_by_delivery = (
        df.groupby('delivery_category')['review_score']
        .mean()
        .reset_index()
    )
    review_by_delivery.columns = ['delivery_category', 'avg_review_score']

    # Order categories logically
    category_order = ['1-3 days', '4-7 days', '8+ days', 'Unknown']
    review_by_delivery['delivery_category'] = pd.Categorical(
        review_by_delivery['delivery_category'],
        categories=category_order,
        ordered=True
    )
    review_by_delivery = review_by_delivery.sort_values('delivery_category')

    return review_by_delivery


def get_order_status_distribution(orders: pd.DataFrame, year: Optional[int] = None) -> pd.DataFrame:
    """
    Calculate distribution of order statuses.

    Parameters
    ----------
    orders : pd.DataFrame
        Orders dataframe with 'order_status' column
    year : int, optional
        Filter by specific year

    Returns
    -------
    pd.DataFrame
        Order status distribution with proportions
    """
    orders_clean = orders.copy()
    orders_clean['order_purchase_timestamp'] = pd.to_datetime(
        orders_clean['order_purchase_timestamp']
    )
    orders_clean['year'] = orders_clean['order_purchase_timestamp'].dt.year

    if year is not None:
        orders_clean = orders_clean[orders_clean['year'] == year]

    distribution = (
        orders_clean['order_status']
        .value_counts(normalize=True)
        .reset_index()
    )
    distribution.columns = ['order_status', 'proportion']
    distribution['proportion'] = distribution['proportion'] * 100
    return distribution


def generate_summary_report(
    sales_data: pd.DataFrame,
    comparison_data: Optional[pd.DataFrame] = None,
    period_label: str = "Current Period",
    comparison_label: str = "Previous Period"
) -> Dict:
    """
    Generate a comprehensive summary report of key metrics.

    Parameters
    ----------
    sales_data : pd.DataFrame
        Sales data for current period
    comparison_data : pd.DataFrame, optional
        Sales data for comparison period
    period_label : str
        Label for current period
    comparison_label : str
        Label for comparison period

    Returns
    -------
    Dict
        Dictionary containing all calculated metrics
    """
    report = {
        'period': period_label,
        'total_revenue': calculate_total_revenue(sales_data),
        'total_orders': calculate_total_orders(sales_data),
        'average_order_value': calculate_average_order_value(sales_data),
        'average_review_score': calculate_average_review_score(sales_data),
        'average_delivery_days': calculate_average_delivery_time(sales_data),
    }

    # Add comparison metrics if comparison data is provided
    if comparison_data is not None:
        report['comparison_period'] = comparison_label
        comparison_revenue = calculate_total_revenue(comparison_data)
        comparison_orders = calculate_total_orders(comparison_data)

        report['revenue_growth'] = calculate_revenue_growth(
            report['total_revenue'],
            comparison_revenue
        )
        report['order_growth'] = calculate_order_growth(
            report['total_orders'],
            comparison_orders
        )
        report['comparison_revenue'] = comparison_revenue
        report['comparison_orders'] = comparison_orders

    return report
