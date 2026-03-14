from analytics.kpi_service import get_purchase_quantity_kpis
from analytics.table_service import get_purchase_quantity_charts


def purchase_quantity_trend_report(db, item_id):
    """
    Build the Purchase Quantity Trend report.
    Combines KPI data and chart datasets.
    """

    try:
        kpis = get_purchase_quantity_kpis(db, item_id)
        charts = get_purchase_quantity_charts(db, item_id)

        return {
            "report_name": "Purchase Quantity Trend",
            "item_id": item_id,
            "kpis": kpis,
            "charts": charts
        }

    except Exception as e:
        return {
            "report_name": "Purchase Quantity Trend",
            "item_id": item_id,
            "error": str(e)
        }