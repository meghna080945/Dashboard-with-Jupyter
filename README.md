# E-commerce Analytics Dashboard

A comprehensive analytics framework for analyzing e-commerce performance metrics including revenue trends, product performance, geographic distribution, and customer satisfaction.

## Overview

This project provides both an interactive Streamlit dashboard and Jupyter notebook for analyzing e-commerce data with a focus on:
- Clean, maintainable code structure
- Configurable date range analysis
- Reusable business metric calculations
- Professional visualizations
- Interactive dashboard with real-time filtering
- Comprehensive documentation

## Project Structure

```
Jupyter-dashboard/
├── dashboard.py               # Streamlit dashboard (NEW)
├── EDA_Refactored.ipynb      # Main analysis notebook (refactored)
├── EDA.ipynb                  # Original analysis notebook
├── data_loader.py             # Data loading and preparation functions
├── business_metrics.py        # Business metric calculation functions
├── requirements.txt           # Python dependencies
├── ecommerce_data/            # Data directory
│   ├── orders_dataset.csv
│   ├── order_items_dataset.csv
│   ├── products_dataset.csv
│   ├── customers_dataset.csv
│   └── order_reviews_dataset.csv
└── README.md                  # This file
```

## Quick Start - Streamlit Dashboard

The fastest way to explore your e-commerce data is through the interactive Streamlit dashboard:

```bash
# Navigate to project directory
cd "/path/to/Jupyter-dashboard"

# Run the dashboard
streamlit run dashboard.py
```

The dashboard will open in your browser at http://localhost:8501

### Dashboard Features

The dashboard provides a professional, interactive interface with:

**Layout:**
- Header with title and year filter (applies to all charts)
- 4 KPI cards showing Total Revenue, Monthly Growth, Average Order Value, and Total Orders
  - Color-coded trend indicators (green for positive, red for negative)
  - Year-over-year comparison
- 2x2 charts grid:
  - Revenue trend line chart (current vs previous year)
  - Top 10 product categories bar chart
  - US choropleth map showing revenue by state
  - Customer satisfaction vs delivery time analysis
- Bottom cards showing Average Delivery Time and Review Score

**Interactivity:**
- Year filter in the header updates all metrics and charts
- Hover over charts for detailed information
- All charts are responsive and professional-styled

## Features

### Configurable Analysis
- Set custom date ranges for analysis (year and/or month)
- Compare performance across different time periods
- Flexible filtering by order status

### Business Metrics
- Revenue analysis (total, growth, trends)
- Order volume and average order value
- Month-over-month growth rates
- Product category performance
- Geographic revenue distribution
- Customer satisfaction metrics
- Delivery performance analysis

### Professional Visualizations
- Interactive plotly charts
- Consistent color schemes
- Clear titles, labels, and legends
- Responsive and publication-ready

## Getting Started

### Prerequisites

- Python 3.8 or higher
- Jupyter Notebook or JupyterLab

### Installation

1. Clone or download this repository

2. Install required dependencies:
```bash
pip install -r requirements.txt
```

### Running the Analysis

1. Launch Jupyter Notebook:
```bash
jupyter notebook
```

2. Open `EDA_Refactored.ipynb`

3. Configure the analysis period in the Configuration section:
```python
# Primary analysis period
ANALYSIS_YEAR = 2023
ANALYSIS_MONTH = None  # None for full year, or 1-12 for specific month

# Comparison period
COMPARISON_YEAR = 2022
COMPARISON_MONTH = None
```

4. Run all cells to generate the complete analysis

## Using the Modules

### Data Loading

```python
from data_loader import load_raw_data, prepare_sales_data

# Load raw data
raw_data = load_raw_data('ecommerce_data')

# Prepare sales data for analysis
sales_data = prepare_sales_data(
    orders=raw_data['orders'],
    order_items=raw_data['order_items'],
    products=raw_data['products'],
    customers=raw_data['customers'],
    reviews=raw_data['reviews'],
    year=2023,
    month=None,
    status_filter='delivered'
)
```

### Business Metrics

```python
import business_metrics as bm

# Calculate revenue metrics
total_revenue = bm.calculate_total_revenue(sales_data)
total_orders = bm.calculate_total_orders(sales_data)
avg_order_value = bm.calculate_average_order_value(sales_data)

# Calculate growth rates
revenue_growth = bm.calculate_revenue_growth(current_revenue, previous_revenue)

# Get category performance
category_revenue = bm.get_revenue_by_category(sales_data)

# Generate comprehensive report
summary = bm.generate_summary_report(sales_data, comparison_data)
```

## Data Dictionary

### Key Datasets

**Orders Dataset**
- `order_id`: Unique identifier for each order
- `customer_id`: Unique identifier for each customer
- `order_status`: Current status (delivered, shipped, canceled, etc.)
- `order_purchase_timestamp`: Date and time when order was placed
- `order_delivered_customer_date`: Date when order was delivered

**Order Items Dataset**
- `order_id`: Reference to orders table
- `product_id`: Reference to products table
- `price`: Item price in USD
- `freight_value`: Shipping cost

**Products Dataset**
- `product_id`: Unique identifier for each product
- `product_category_name`: Product category

**Customers Dataset**
- `customer_id`: Unique identifier for each customer
- `customer_state`: US state abbreviation
- `customer_city`: City name

**Reviews Dataset**
- `review_id`: Unique identifier for each review
- `order_id`: Reference to orders table
- `review_score`: Customer rating from 1 (worst) to 5 (best)

### Business Metrics

- **Revenue**: Total price value from delivered orders
- **Average Order Value (AOV)**: Mean order total across all orders
- **Revenue Growth**: Percentage change in revenue between periods
- **Delivery Time**: Days from order purchase to customer delivery
- **Review Score**: Customer satisfaction rating (1-5 scale)

## Analysis Sections

The refactored notebook includes the following sections:

1. **Introduction & Business Objectives** - Overview and key questions
2. **Data Dictionary** - Explanation of datasets and metrics
3. **Configuration** - Customizable analysis parameters
4. **Data Loading & Preparation** - Data import and cleaning
5. **Revenue Analysis** - Total revenue, growth, and trends
6. **Product Category Analysis** - Performance by product category
7. **Geographic Analysis** - Revenue distribution by state
8. **Customer Experience Analysis** - Reviews and delivery performance
9. **Summary & Key Insights** - Comprehensive findings

## Key Improvements from Original Notebook

### Code Quality
- Modular design with reusable functions
- Eliminated code duplication
- Fixed pandas SettingWithCopyWarnings
- Consistent naming conventions
- Comprehensive docstrings

### Structure
- Logical section organization
- Table of contents with navigation
- Clear markdown documentation
- Data dictionary included

### Configurability
- Date range parameters (year/month)
- Easy period comparison
- Flexible filtering options

### Visualizations
- Descriptive titles with date ranges
- Proper axis labels with units
- Business-oriented color schemes
- Interactive plotly charts
- Professional formatting

### Maintainability
- Separated concerns (data loading vs. metrics)
- Easy to extend with new metrics
- Clear documentation
- Reusable code modules

## Customization

### Adding New Metrics

1. Add calculation function to `business_metrics.py`:
```python
def calculate_custom_metric(sales_data: pd.DataFrame) -> float:
    """
    Calculate your custom metric.
    """
    return sales_data['column'].custom_calculation()
```

2. Use in notebook:
```python
import business_metrics as bm
custom_result = bm.calculate_custom_metric(sales_data)
```

### Adding New Visualizations

Use the existing visualization patterns with plotly:
```python
import plotly.express as px

fig = px.bar(
    data,
    x='category',
    y='value',
    title=f'Your Title - {get_date_range_label(ANALYSIS_YEAR, ANALYSIS_MONTH)}',
    labels={'category': 'Category Label', 'value': 'Value Label'}
)

fig.update_layout(plot_bgcolor='white')
fig.show()
```

## Best Practices

1. Always configure analysis parameters in the Configuration section
2. Run all data loading cells before analysis cells
3. Use the provided functions for calculations instead of inline code
4. Include date range in visualization titles
5. Document any custom modifications

## Troubleshooting

### Common Issues

**Import Error**: Module not found
- Ensure you're running Jupyter from the project directory
- Verify all files are in the same directory

**Data Not Found**: CSV files not loading
- Check that `ecommerce_data` directory exists
- Verify CSV files are present and named correctly

**No Data for Date Range**: Empty results
- Verify the year/month exists in your dataset
- Check the order_status filter matches your data

## Contributing

To extend this analysis:
1. Add new functions to the appropriate module
2. Include docstrings with parameters and returns
3. Update this README with new features
4. Test with different date ranges

## License

This project is provided for educational and analytical purposes.

## Contact

For questions or issues, please refer to the project documentation or contact the project maintainer.
