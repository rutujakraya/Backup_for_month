from analytics.executor import run_query
from analytics.kpi_queries import (
    VENDOR_WISE_PURCHASE,
    DEPARTMENT_WISE_ISSUANCE,
    STORE_WISE_STOCK,
    MONTHLY_PURCHASE_TREND,
)


def get_purchase_quantity_charts(db, item_id):
    """
    Fetch all chart datasets required for the
    Purchase Quantity Trend report
    """

    vendor_data = run_query(db, VENDOR_WISE_PURCHASE, {"item_id": item_id})
    department_data = run_query(db, DEPARTMENT_WISE_ISSUANCE, {"item_id": item_id})
    store_data = run_query(db, STORE_WISE_STOCK, {"item_id": item_id})
    monthly_data = run_query(db, MONTHLY_PURCHASE_TREND, {"item_id": item_id})

    return {
        "vendor_purchase": vendor_data,
        "department_issuance": department_data,
        "store_stock": store_data,
        "monthly_purchase": monthly_data,
    }