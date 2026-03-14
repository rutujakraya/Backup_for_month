"""
Central registry of all KPI SQL expressions.

RULES
- Every KPI used in reports/config.py must have SQL here.
- SQL must return the KPI using the SAME alias name.

Example:
SUM(quantity) AS total_purchase_qty
"""

# --------------------------------------------------
# KPI SQL REGISTRY
# --------------------------------------------------
METRICS_SQL = {

    # --------------------------------------------------
    # PURCHASE KPIs
    # --------------------------------------------------
    # Total quantity purchased
    "total_purchase_qty": """
        SUM(pi.requested_quantity) AS total_purchase_qty
    """,

    # Total quantity issued
    "total_issued_qty": """
        SUM(ii.issue_quantity) AS total_issued_qty
    """,

    # Current stock
    "current_stock": """
        SUM(inv.current_stock) AS current_stock
    """,

    # Lowest stock level
    "lowest_stock": """
        MIN(inv.current_stock) AS lowest_stock
    """,

    # Highest stock level
    "highest_stock": """
        MAX(inv.current_stock) AS highest_stock
    """,

}


# --------------------------------------------------
# GROUPING DIMENSIONS
# Used by SQL builder for charts / distributions
# --------------------------------------------------
DIMENSIONS = {

    # Vendor distribution
    "vendor": "p.vendor_id",

    # Department issuance
    "department": "d.department_name",

    # Store stock
    "store": "s.store_name",

    # Monthly trend
    "month": "DATE_TRUNC('month', p.created_at)"
}


# --------------------------------------------------
# FUTURE KPI EXAMPLES
# --------------------------------------------------

# "inventory_turnover": """
#     SUM(issue_quantity) / NULLIF(AVG(current_stock),0)
#     AS inventory_turnover
# """

# "avg_purchase_price": """
#     AVG(per_unit_rate) AS avg_purchase_price
# """