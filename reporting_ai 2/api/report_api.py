"""
Report API

Pipeline implemented here:

report intent
→ planner (analysis plan)
→ SQL builder
→ executor
→ fact package
→ visualization JSON
→ response to UI
"""

import json
from fastapi import APIRouter
from fastapi.responses import FileResponse
from reasoning.planner import get_report_plan
from analytics.sql_builder import (
    get_kpi_query,
    get_monthly_trend_query,
    get_vendor_purchase_query,
    get_department_issuance_query,
    get_store_stock_query,
)
from analytics.executor import run_query
from charts.chart_generator import build_all_charts
from llm.explanation_engine import (
    build_item_report_text,
    generate_procurement_insights,
    generate_procurement_recommendations,
)

router = APIRouter()


def build_fact_package_for_purchase_trend(item_id: str, plan: dict) -> dict:
    """
    Build complete fact package for Purchase Quantity Trend Report.
    
    Returns structure:
    {
        "kpis": {...},
        "trend": [...],
        "distributions": {
            "vendor": [...],
            "department": [...],
            "store": [...]
        }
    }
    """
    
    # --------------------------------------------------
    # EXECUTE KPI QUERY
    # Computes global totals (no grouping)
    # --------------------------------------------------
    kpi_sql = get_kpi_query(item_id)
    kpi_rows = run_query(kpi_sql)
    
    kpis = {}
    if kpi_rows:
        kpis = {
            "total_purchase_qty": float(kpi_rows[0].get("total_purchase_qty", 0)),
            "total_issued_qty": float(kpi_rows[0].get("total_issued_qty", 0)),
            "current_stock": float(kpi_rows[0].get("current_stock", 0)),
            "lowest_stock": float(kpi_rows[0].get("lowest_stock", 0)) if kpi_rows[0].get("lowest_stock") else 0,
            "highest_stock": float(kpi_rows[0].get("highest_stock", 0)) if kpi_rows[0].get("highest_stock") else 0,
        }
    
    # --------------------------------------------------
    # EXECUTE TREND QUERY
    # Monthly purchase quantities
    # --------------------------------------------------
    trend_sql = get_monthly_trend_query(item_id)
    trend_rows = run_query(trend_sql)
    
    trend = [
        {
            "month": str(row.get("month", "")),
            "total_purchase_qty": float(row.get("total_purchase_qty", 0))
        }
        for row in trend_rows
    ]
    
    # --------------------------------------------------
    # EXECUTE DISTRIBUTION QUERIES
    # Breakdown by vendor, department, store
    # --------------------------------------------------
    vendor_sql = get_vendor_purchase_query(item_id)
    vendor_rows = run_query(vendor_sql)
    vendor_dist = [
        {
            "vendor": str(row.get("vendor", "")),
            "total_purchase_qty": float(row.get("total_purchase_qty", 0))
        }
        for row in vendor_rows
    ]
    
    department_sql = get_department_issuance_query(item_id)
    department_rows = run_query(department_sql)
    department_dist = [
        {
            "department": str(row.get("department", "")),
            "total_issued_qty": float(row.get("total_issued_qty", 0))
        }
        for row in department_rows
    ]
    
    store_sql = get_store_stock_query(item_id)
    store_rows = run_query(store_sql)
    store_dist = [
        {
            "store": str(row.get("store", "")),
            "current_stock": float(row.get("current_stock", 0))
        }
        for row in store_rows
    ]
    
    # --------------------------------------------------
    # BUILD FACT PACKAGE
    # --------------------------------------------------
    return {
        "kpis": kpis,
        "trend": trend,
        "distributions": {
            "vendor": vendor_dist,
            "department": department_dist,
            "store": store_dist
        }
    }


@router.get("/report/{report_id}")
def generate_report(report_id: str, item_id: str | None = None):
    """
    Main reporting pipeline
    
    Takes report_id and item_id →
    returns KPIs, trends, distributions, charts, insights, and narrative
    """
    
    if not item_id:
        return {"error": "item_id is required"}
    
    # --------------------------------------------------
    # 1️⃣ REPORT INTENT → ANALYSIS PLAN
    # --------------------------------------------------
    plan = get_report_plan(report_id)

    # --------------------------------------------------
    # 2️⃣ BUILD FACT PACKAGE FROM QUERIES
    # --------------------------------------------------
    if report_id == "purchase_quantity_trend":
        facts = build_fact_package_for_purchase_trend(item_id, plan)
    else:
        return {"error": f"Unknown report_id: {report_id}"}

    # --------------------------------------------------
    # 3️⃣ BUILD VISUALIZATIONS FROM FACTS
    # Charts are generated from fact data only
    # NO additional database queries
    # --------------------------------------------------
    try:
        charts = build_all_charts(facts)
    except Exception as e:
        # Charts are optional; proceed without them if generation fails
        charts = []

    # --------------------------------------------------
    # 4️⃣ GENERATE ACTIONABLE INSIGHTS
    # Insights derived from fact package
    # --------------------------------------------------
    try:
        insights = generate_procurement_insights(facts)
    except Exception:
        insights = []

    # --------------------------------------------------
    # 5️⃣ DERIVE RECOMMENDATIONS
    # Deterministic suggestions based on analytics
    # --------------------------------------------------
    try:
        recommendations = generate_procurement_recommendations(facts)
    except Exception:
        recommendations = []

    # --------------------------------------------------
    # 6️⃣ GENERATE LLM NARRATIVE
    # Use entire context (facts, charts, insights, recs)
    # --------------------------------------------------
    try:
        narrative = build_item_report_text(
            facts,
            charts,
            insights,
            recommendations,
        )
    except Exception:
        narrative = ""

    # after charts generated we may want them in narrative call (optional)
    # but not strictly needed since text already generated above
    # --------------------------------------------------
    # FINAL RESPONSE
    # --------------------------------------------------
    response = {
        "report_id": report_id,
        "plan": plan,
        "facts": facts,
        "charts": charts,
        "insights": insights,
        "recommendations": recommendations,
        "narrative": narrative,
    }
    
    # Print final report JSON to terminal for UI team
    print("\n" + "="*70)
    print("FINAL REPORT JSON FOR UI TEAM:")
    print("="*70)
    print(json.dumps(response, indent=2))
    print("="*70 + "\n")
    
    return response
