"""
Central report configuration.

ADD NEW REPORTS HERE ONLY.
Do NOT modify other files when adding a report.
"""

REPORTS = {

    # --------------------------------------------------
    # PURCHASE QUANTITY TREND REPORT
    # --------------------------------------------------
    "purchase_quantity_trend": {

        # Basic metadata
        "name": "Purchase Quantity Trend",
        "domain": "item",

        # --------------------------------------------------
        # KPIs TO COMPUTE
        # If new KPI added in future:
        # 1️⃣ Add KPI name here
        # 2️⃣ Add SQL in analytics/metrics_registry.py
        # --------------------------------------------------
        "kpis": [
            "total_purchase_qty",
            "total_issued_qty",
            "current_stock",
            "lowest_stock",
            "highest_stock"
        ],

        # --------------------------------------------------
        # GROUPING DIMENSIONS
        # Used for distributions / trends
        # --------------------------------------------------
        "group_by": [
            "vendor",
            "department",
            "store",
            "month"
        ],

        # --------------------------------------------------
        # FACT TYPES ENGINE SHOULD BUILD
        # future reports can add new fact types
        # --------------------------------------------------
        "facts": [
            "kpis",
            "trend",
            "distribution"
        ],

        # --------------------------------------------------
        # CHARTS UI SHOULD RENDER
        # If new chart needed add here
        # chart_generator.py will read this
        # --------------------------------------------------
        "charts": [
            "vendor_purchase_bar",
            "department_issuance_bar",
            "store_stock_pie",
            "monthly_purchase_line"
        ]
    }

}


# --------------------------------------------------
# FUTURE REPORTS
# Add new reports below this line
# --------------------------------------------------

# Example:
#
# "vendor_price_analysis": {
#     "name": "Vendor Price Analysis",
#     "domain": "vendor",
#     "kpis": ["avg_price","min_price","max_price"],
#     "group_by": ["vendor","month"],
#     "facts": ["kpis","trend"],
#     "charts": ["vendor_price_bar","price_trend_line"]
# }