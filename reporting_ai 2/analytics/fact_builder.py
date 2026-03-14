"""
Fact Builder

Transforms raw SQL rows → structured fact package
used by UI, charts, LLM and PDF.

The fact package standardizes report outputs.
"""

def build_fact_package(plan, rows):
    """
    Convert SQL result rows into structured facts.

    plan → analysis plan from planner
    rows → SQL results from executor
    """

    facts = {
        "kpis": {},
        "trend": [],
        "distributions": {}
    }

    # --------------------------------------------------
    # KPI FACTS
    # If KPIs exist in rows (single aggregated row)
    # extract them here
    # --------------------------------------------------
    if rows:
        first = rows[0]

        for metric in plan["metrics"]:
            if metric in first:
                facts["kpis"][metric] = first[metric]

    # --------------------------------------------------
    # TREND FACT
    # Used for line charts (monthly trends etc.)
    # --------------------------------------------------
    if "month" in plan["group_by"]:
        facts["trend"] = rows

    # --------------------------------------------------
    # DISTRIBUTION FACTS
    # Used for vendor/store/department charts
    # --------------------------------------------------
    for dim in plan["group_by"]:
        if dim != "month":
            facts["distributions"][dim] = rows

    return facts


# --------------------------------------------------
# FUTURE EXTENSIONS
# --------------------------------------------------

# Future report facts may include:
#
# facts["comparisons"]
# facts["rankings"]
# facts["anomalies"]
#
# Extend the builder logic here when new
# analytical report types are introduced.