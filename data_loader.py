"""
Data Loading and Preparation Module for E-commerce Analysis

This module handles loading, cleaning, and preparing e-commerce datasets
for analysis. It provides functions to load data from CSV files and
prepare combined datasets for business metric calculations.
"""

import pandas as pd
from typing import Dict, Optional, Tuple
import warnings

warnings.filterwarnings('ignore', category=pd.errors.SettingWithCopyWarning)


def load_raw_data(data_dir: str = 'ecommerce_data') -> Dict[str, pd.DataFrame]:
    """
    Load all raw e-commerce datasets from CSV files.

    Parameters
    ----------
    data_dir : str, default='ecommerce_data'
        Directory containing the CSV data files

    Returns
    -------
    Dict[str, pd.DataFrame]
        Dictionary containing all loaded dataframes with keys:
        - 'orders': Order information
        - 'order_items': Order line items with pricing
        - 'products': Product catalog
        - 'customers': Customer information
        - 'reviews': Order reviews and ratings
    """
    datasets = {}

    # Load orders
    datasets['orders'] = pd.read_csv(f'{data_dir}/orders_dataset.csv')

    # Load order items
    datasets['order_items'] = pd.read_csv(f'{data_dir}/order_items_dataset.csv')

    # Load products
    datasets['products'] = pd.read_csv(f'{data_dir}/products_dataset.csv')

    # Load customers
    datasets['customers'] = pd.read_csv(f'{data_dir}/customers_dataset.csv')

    # Load reviews
    datasets['reviews'] = pd.read_csv(f'{data_dir}/order_reviews_dataset.csv')

    return datasets


def prepare_sales_data(
    orders: pd.DataFrame,
    order_items: pd.DataFrame,
    products: pd.DataFrame,
    customers: pd.DataFrame,
    reviews: pd.DataFrame,
    year: Optional[int] = None,
    month: Optional[int] = None,
    status_filter: str = 'delivered'
) -> pd.DataFrame:
    """
    Prepare and merge sales data with date filtering.

    This function combines order, item, product, customer, and review data
    into a single dataframe suitable for analysis. It filters by order status
    and optionally by date range.

    Parameters
    ----------
    orders : pd.DataFrame
        Orders dataset
    order_items : pd.DataFrame
        Order items dataset
    products : pd.DataFrame
        Products dataset
    customers : pd.DataFrame
        Customers dataset
    reviews : pd.DataFrame
        Reviews dataset
    year : int, optional
        Filter data for specific year
    month : int, optional
        Filter data for specific month (requires year parameter)
    status_filter : str, default='delivered'
        Filter orders by status (e.g., 'delivered', 'all')

    Returns
    -------
    pd.DataFrame
        Combined and filtered sales data with columns from all input datasets
    """
    # Create a copy of orders and parse timestamps
    orders_clean = orders.copy()
    orders_clean['order_purchase_timestamp'] = pd.to_datetime(
        orders_clean['order_purchase_timestamp']
    )
    orders_clean['order_delivered_customer_date'] = pd.to_datetime(
        orders_clean['order_delivered_customer_date']
    )

    # Extract year and month
    orders_clean['year'] = orders_clean['order_purchase_timestamp'].dt.year
    orders_clean['month'] = orders_clean['order_purchase_timestamp'].dt.month

    # Merge order items with orders
    sales_data = pd.merge(
        order_items[['order_id', 'order_item_id', 'product_id', 'price', 'freight_value']],
        orders_clean[[
            'order_id', 'customer_id', 'order_status',
            'order_purchase_timestamp', 'order_delivered_customer_date',
            'year', 'month'
        ]],
        on='order_id',
        how='left'
    )

    # Filter by order status if specified
    if status_filter != 'all':
        sales_data = sales_data[sales_data['order_status'] == status_filter].copy()

    # Filter by year if specified
    if year is not None:
        sales_data = sales_data[sales_data['year'] == year].copy()

    # Filter by month if specified (requires year)
    if month is not None:
        if year is None:
            raise ValueError("Year parameter is required when filtering by month")
        sales_data = sales_data[sales_data['month'] == month].copy()

    # Merge with products
    sales_data = pd.merge(
        sales_data,
        products[['product_id', 'product_category_name']],
        on='product_id',
        how='left'
    )

    # Merge with customers
    sales_data = pd.merge(
        sales_data,
        customers[['customer_id', 'customer_state', 'customer_city']],
        on='customer_id',
        how='left'
    )

    # Merge with reviews
    sales_data = pd.merge(
        sales_data,
        reviews[['order_id', 'review_score']],
        on='order_id',
        how='left'
    )

    # Calculate delivery time in days
    sales_data['delivery_days'] = (
        sales_data['order_delivered_customer_date'] -
        sales_data['order_purchase_timestamp']
    ).dt.days

    return sales_data


def get_date_range_label(year: Optional[int] = None, month: Optional[int] = None) -> str:
    """
    Generate a human-readable label for the date range.

    Parameters
    ----------
    year : int, optional
        Year value
    month : int, optional
        Month value

    Returns
    -------
    str
        Formatted date range label
    """
    if year is None:
        return "All Time"
    elif month is None:
        return f"{year}"
    else:
        month_names = [
            'January', 'February', 'March', 'April', 'May', 'June',
            'July', 'August', 'September', 'October', 'November', 'December'
        ]
        return f"{month_names[month-1]} {year}"


def filter_by_date_range(
    df: pd.DataFrame,
    year: Optional[int] = None,
    month: Optional[int] = None
) -> pd.DataFrame:
    """
    Filter a dataframe by year and/or month.

    Parameters
    ----------
    df : pd.DataFrame
        Dataframe with 'year' and 'month' columns
    year : int, optional
        Filter by year
    month : int, optional
        Filter by month (requires year parameter)

    Returns
    -------
    pd.DataFrame
        Filtered dataframe
    """
    filtered_df = df.copy()

    if year is not None:
        filtered_df = filtered_df[filtered_df['year'] == year]

    if month is not None:
        if year is None:
            raise ValueError("Year parameter is required when filtering by month")
        filtered_df = filtered_df[filtered_df['month'] == month]

    return filtered_df


def categorize_delivery_time(days: float) -> str:
    """
    Categorize delivery time into buckets.

    Parameters
    ----------
    days : float
        Number of delivery days

    Returns
    -------
    str
        Delivery time category
    """
    if pd.isna(days):
        return 'Unknown'
    elif days <= 3:
        return '1-3 days'
    elif days <= 7:
        return '4-7 days'
    else:
        return '8+ days'
