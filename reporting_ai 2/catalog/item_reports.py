ITEM_REPORTS = {
    "purchase_analysis": {
        "monthly_trends": {
            "last_month_vs_current": {
                "report_id": "item_last_month_vs_current",
                "group_by": None,
                "metrics": [
                    "total_quantity",
                    "total_spend",
                    "avg_price",
                    "po_count",
                    "unique_vendors"
                ],
                "chart": "kpi_cards"
            },
            "last_6_month_trend": {
                "report_id": "item_6_month_trend",
                "group_by": "month",
                "metrics": [
                    "total_quantity",
                    "total_spend",
                    "avg_price",
                    "po_count",
                    "unique_vendors"
                ],
                "chart": "line"
            },
            "ytd_purchase": {
                "report_id": "item_ytd",
                "group_by": "month",
                "metrics": [
                    "total_quantity",
                    "total_spend",
                    "avg_price",
                    "po_count"
                ],
                "chart": "line"
            }
        },

        "price_history": {
            "price_trend": {
                "report_id": "item_price_trend",
                "group_by": "month",
                "metrics": [
                    "avg_price",
                    "max_price",
                    "min_price"
                ],
                "chart": "line"
            },

            "vendor_price_comparison": {
                "report_id": "item_vendor_price",
                "group_by": "vendor",
                "metrics": [
                    "avg_price",
                    "latest_price"
                ],
                "chart": "bar"
            },

            "lowest_price_tracking": {
                "report_id": "item_lowest_price",
                "group_by": None,
                "metrics": [
                    "lowest_price",
                    "lowest_price_vendor"
                ],
                "chart": "kpi_cards"
            }
        }
    }
}