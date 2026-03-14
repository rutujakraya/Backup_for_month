from analytics.executor import run_query
from analytics.kpi_queries import (
    TOTAL_PURCHASE_QUANTITY,
    TOTAL_ISSUED_QUANTITY,
    CURRENT_STOCK,
    STOCK_LEVEL_RANGE,
)


def get_purchase_quantity_kpis(db, item_id):
    """
    Fetch all KPI values required for the Purchase Quantity Trend report
    """

    total_purchase = run_query(db, TOTAL_PURCHASE_QUANTITY, {"item_id": item_id})
    total_issued = run_query(db, TOTAL_ISSUED_QUANTITY, {"item_id": item_id})
    current_stock = run_query(db, CURRENT_STOCK, {"item_id": item_id})
    stock_range = run_query(db, STOCK_LEVEL_RANGE, {"item_id": item_id})

    return {
        "total_purchase_quantity": total_purchase,
        "total_issued_quantity": total_issued,
        "current_stock": current_stock,
        "lowest_stock": stock_range.get("lowest_stock", 0) if stock_range else 0,
        "highest_stock": stock_range.get("highest_stock", 0) if stock_range else 0,
    }