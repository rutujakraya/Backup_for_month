import requests

# --------------------------------------------
# LLM Configuration
# --------------------------------------------
OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL = "llama3:8b"
REQUEST_TIMEOUT = 5  # seconds

# Stock risk threshold (in units)
STOCK_RISK_THRESHOLD = 100


# --------------------------------------------------
# INSIGHT GENERATION (No LLM required)
# --------------------------------------------------
def generate_procurement_insights(facts):
    """
    Generate actionable insights from fact package.

    Returns a list of strings describing the most important findings.
    Insights are only created when valid, non-zero data exists.
    """

    insights = []
    kpis = facts.get("kpis", {})
    trend = facts.get("trend", [])
    distributions = facts.get("distributions", {})

    # Helper to check valid positive value
    def _positive(val):
        return isinstance(val, (int, float)) and not (val != val) and val > 0

    # --------------------------------------------------
    # INSIGHT 1: TOP VENDOR
    # --------------------------------------------------
    vendors = [v for v in distributions.get("vendor", []) if _positive(v.get("total_purchase_qty"))]
    if vendors:
        top_vendor = max(vendors, key=lambda x: x.get("total_purchase_qty", 0))
        vendor_name = top_vendor.get("vendor", "Unknown vendor")
        vendor_qty = top_vendor.get("total_purchase_qty", 0)
        total_purchases = sum(v.get("total_purchase_qty", 0) for v in vendors)

        if total_purchases > 0:
            vendor_pct = round(100 * vendor_qty / total_purchases, 1)
            insights.append(
                f"Vendor {vendor_name} is the primary supplier, contributing {vendor_pct}% of total purchases ({vendor_qty} units)."
            )

    # --------------------------------------------------
    # INSIGHT 2: TOP CONSUMING DEPARTMENT
    # --------------------------------------------------
    departments = [d for d in distributions.get("department", []) if _positive(d.get("total_issued_qty"))]
    if departments:
        top_dept = max(departments, key=lambda x: x.get("total_issued_qty", 0))
        dept_name = top_dept.get("department", "Unknown department")
        dept_qty = top_dept.get("total_issued_qty", 0)
        total_issued = kpis.get("total_issued_qty", 0)

        if _positive(total_issued):
            dept_pct = round(100 * dept_qty / total_issued, 1)
            insights.append(
                f"The {dept_name} department is the largest consumer, accounting for {dept_pct}% of total issuances ({dept_qty} units)."
            )

    # --------------------------------------------------
    # INSIGHT 3: STORE WITH HIGHEST STOCK
    # --------------------------------------------------
    stores = [s for s in distributions.get("store", []) if _positive(s.get("current_stock"))]
    if stores:
        max_store = max(stores, key=lambda x: x.get("current_stock", 0))
        store_name = max_store.get("store", "Unknown store")
        store_stock = max_store.get("current_stock", 0)
        total_stock = kpis.get("current_stock", 0)

        if _positive(total_stock):
            store_pct = round(100 * store_stock / total_stock, 1)
            insights.append(
                f"Store {store_name} holds the highest inventory, maintaining {store_pct}% of total stock ({store_stock} units)."
            )

    # --------------------------------------------------
    # INSIGHT 4: PURCHASE TREND DIRECTION
    # --------------------------------------------------
    valid_trend = [m for m in trend if _positive(m.get("total_purchase_qty"))]
    if len(valid_trend) >= 2:
        first_months = valid_trend[:min(3, len(valid_trend))]
        last_months = valid_trend[max(0, len(valid_trend) - 3) :]

        first_avg = sum(m.get("total_purchase_qty", 0) for m in first_months) / len(first_months)
        last_avg = sum(m.get("total_purchase_qty", 0) for m in last_months) / len(last_months)

        if first_avg > 0:
            change_pct = round(100 * (last_avg - first_avg) / first_avg, 1)
            if change_pct > 5:
                insights.append(
                    f"Purchase activity shows an upward trend, with monthly quantities increasing by {change_pct}% from early to recent periods."
                )
            elif change_pct < -5:
                insights.append(
                    f"Purchase activity shows a downward trend, with monthly quantities declining by {abs(change_pct)}% from early to recent periods."
                )
            else:
                insights.append(
                    f"Purchase activity remains relatively stable, with monthly quantities varying by only {abs(change_pct)}%."
                )

    # --------------------------------------------------
    # INSIGHT 5: STOCK RISK DETECTION
    # --------------------------------------------------
    lowest_stock = kpis.get("lowest_stock", 0)
    highest_stock = kpis.get("highest_stock", 0)
    current_stock = kpis.get("current_stock", 0)

    if _positive(lowest_stock) and lowest_stock < STOCK_RISK_THRESHOLD:
        insights.append(
            f"RISK ALERT: Minimum stock level ({lowest_stock} units) has fallen below the safety threshold of {STOCK_RISK_THRESHOLD} units. Consider increasing reorder quantities."
        )

    if _positive(current_stock) and _positive(highest_stock) and current_stock < (highest_stock * 0.3):
        insights.append(
            f"Current inventory ({current_stock} units) is significantly low compared to historical maximum ({highest_stock} units). Monitor stock levels closely."
        )

    return insights


# --------------------------------------------------
# RECOMMENDATION GENERATION
# --------------------------------------------------
def generate_procurement_recommendations(facts):
    """
    Derive actionable recommendations from facts and insights.

    Rules:
      * stock risk -> increase reorder / adjust safety stock
      * vendor concentration (>60%) -> diversify suppliers
      * department over-consumption (>50%) -> review usage & forecast
      * trend changes -> adapt procurement plans
    """

    recs = []
    kpis = facts.get("kpis", {})
    distributions = facts.get("distributions", {})
    trend = facts.get("trend", [])

    # helper for positive
    def _positive(v):
        return isinstance(v, (int, float)) and not (v != v) and v > 0

    # stock risk
    lowest = kpis.get("lowest_stock", 0)
    highest = kpis.get("highest_stock", 0)
    current = kpis.get("current_stock", 0)
    if _positive(lowest) and lowest < STOCK_RISK_THRESHOLD:
        recs.append("Increase reorder quantity to prevent stockouts.")
        recs.append("Adjust the safety stock threshold based on demand variability.")
    if _positive(current) and _positive(highest) and current < (highest * 0.3):
        recs.append("Monitor inventory closely and consider expedited replenishment.")

    # vendor concentration
    vendors = [v for v in distributions.get("vendor", []) if _positive(v.get("total_purchase_qty"))]
    if vendors:
        total = sum(v.get("total_purchase_qty", 0) for v in vendors)
        if total > 0:
            top = max(vendors, key=lambda x: x.get("total_purchase_qty", 0))
            if top.get("total_purchase_qty", 0) / total > 0.6:
                recs.append("Diversify supplier base to mitigate concentration risk.")
                recs.append("Evaluate secondary vendors for critical items.")

    # department consumption
    depts = [d for d in distributions.get("department", []) if _positive(d.get("total_issued_qty"))]
    if depts:
        total_issue = kpis.get("total_issued_qty", 0)
        if _positive(total_issue):
            topd = max(depts, key=lambda x: x.get("total_issued_qty", 0))
            if topd.get("total_issued_qty", 0) / total_issue > 0.5:
                recs.append("Review departmental usage patterns for efficiency.")
                recs.append("Implement consumption forecasting for high-usage departments.")

    # trend
    valid_trend = [m for m in trend if _positive(m.get("total_purchase_qty"))]
    if len(valid_trend) >= 2 and _positive(valid_trend[0].get("total_purchase_qty")):
        first = valid_trend[0].get("total_purchase_qty")
        last = valid_trend[-1].get("total_purchase_qty")
        change = (last - first) / first if first != 0 else 0
        if change > 0.1:
            recs.append("Anticipate increasing demand and adjust procurement plans accordingly.")
        elif change < -0.1:
            recs.append("Investigate reasons for declining demand and adjust inventory levels.")

    return recs


# --------------------------------------------
# Main LLM Narrative Builder
# --------------------------------------------
def build_item_report_text(facts, charts, insights, recommendations):
    """
    Builds narrative report using LLM. If LLM fails, fallback to template.

    The prompt now includes full facts, chart JSON, insights and recommendations.
    """

    import json

    prompt = f"""
You are a procurement analytics expert.

Analyze the following report data and write a professional business narrative.
Include these sections exactly:
- Executive Summary
- Key Insights
- Operational Analysis
- Recommendations
- Summary

Provide clear interpretations and avoid repeating raw KPI numbers.

KPIs:
{json.dumps(facts.get('kpis', {}), indent=2)}

Charts:
{json.dumps(charts, indent=2)}

Insights Detected:
{json.dumps(insights, indent=2)}

Recommendations (derived):
{json.dumps(recommendations, indent=2)}

Use procurement and supply chain terminology.
"""

    try:
        response = requests.post(
            OLLAMA_URL,
            json={
                "model": MODEL,
                "prompt": prompt,
                "stream": False
            },
            timeout=REQUEST_TIMEOUT,
        )
        response.raise_for_status()
        return response.json().get("response", "")
    except Exception:
        return _generate_fallback_text(facts, insights, recommendations)

# --------------------------------------------
# Fallback Template (No LLM required)
# --------------------------------------------
def _generate_fallback_text(facts, insights, recommendations):
    """
    Generates a basic narrative using available facts, insights and recommendations.
    """
    kpis = facts.get("kpis", {})
    trend = facts.get("trend", [])

    lines = []
    lines.append("Executive Summary")
    if trend:
        lines.append("Procurement volumes have shown a " +
                     ("steady increase" if trend[-1].get("total_purchase_qty",0) >= trend[0].get("total_purchase_qty",0) else "decline") +
                     " over the reporting period.")
    lines.append("")

    lines.append("Key Insights")
    for ins in insights:
        lines.append(f"- {ins}")
    lines.append("")

    lines.append("Operational Analysis")
    if trend:
        val = trend[-1].get("total_purchase_qty",0) - trend[0].get("total_purchase_qty",0)
        lines.append(f"The latest month changed by {val} units compared to the first month.")
    lines.append("")

    lines.append("Recommendations")
    for rec in recommendations:
        lines.append(f"- {rec}")
    lines.append("")

    lines.append("Summary")
    lines.append("This report provides insights into procurement trends and inventory levels to support decision making.")

    return "\n".join(lines)


# --------------------------------------------
# Main LLM Narrative Builder
# --------------------------------------------
def build_item_report_text(kpis, monthly_data):
    """
    Builds narrative report using LLM.
    If LLM fails, system falls back to template text.

    NOTE:
    If new KPIs are added in future reports,
    update the prompt section below.
    """

    prompt = f"""
You are a procurement analytics expert.

Generate a professional business report for ITEM PURCHASE ANALYSIS.

KPIs:
Total Purchased Quantity: {kpis.get('total_purchase_qty', 0)}
Total Issued Quantity: {kpis.get('total_issued_qty', 0)}
Current Stock: {kpis.get('current_stock', 0)}
Lowest Stock Level: {kpis.get('lowest_stock', 0)}
Highest Stock Level: {kpis.get('highest_stock', 0)}

Monthly Trend Data:
{monthly_data}

Write sections:

1. Narrative
2. Key Insights
3. Recommendations
4. Summary

Use professional procurement and supply chain language.
"""

    try:
        response = requests.post(
            OLLAMA_URL,
            json={
                "model": MODEL,
                "prompt": prompt,
                "stream": False
            },
            timeout=REQUEST_TIMEOUT
        )

        response.raise_for_status()

        return response.json().get("response", "")

    except Exception:
        # fallback if LLM fails
        return _generate_fallback_text(kpis, monthly_data)


# --------------------------------------------
# Fallback Template (No LLM required)
# --------------------------------------------
def _generate_fallback_text(kpis, monthly_data):
    """
    Generates simple report if LLM is unavailable.

    IMPORTANT:
    If new KPIs are added in analytics layer,
    update this section as well.
    """

    return f"""
ITEM PURCHASE ANALYSIS REPORT

Executive Summary
=================
This report summarizes procurement activity and stock movement for the selected item.

Key Performance Indicators
===========================
• Total Purchased Quantity: {kpis.get('total_purchase_qty', 0)}
• Total Issued Quantity: {kpis.get('total_issued_qty', 0)}
• Current Stock Level: {kpis.get('current_stock', 0)}
• Lowest Stock Level Observed: {kpis.get('lowest_stock', 0)}
• Highest Stock Level Observed: {kpis.get('highest_stock', 0)}

Analysis
========
The organization has procured a total of {kpis.get('total_purchase_qty', 0)} units of the item.

Out of this, {kpis.get('total_issued_qty', 0)} units have been issued to departments, leaving a current inventory level of {kpis.get('current_stock', 0)} units.

Stock levels have fluctuated between {kpis.get('lowest_stock', 0)} and {kpis.get('highest_stock', 0)} units during the reporting period.

Recommendations
===============
1. Monitor stock levels to avoid shortages.
2. Maintain optimal reorder levels.
3. Analyze vendor purchasing patterns.
4. Review monthly procurement trends for optimization.

Summary
=======
This report provides insight into procurement quantity, issuance activity, and inventory levels for the selected item.
"""