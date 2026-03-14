"""
Planner converts report intent → analysis plan.

It reads report configuration and produces
a deterministic plan for SQL + fact generation.
"""

from reports.config import REPORTS


def get_report_plan(report_id: str):
    """
    Convert report_id into an analysis plan.

    Future changes:
    - add reasoning rules here
    - add dynamic metric selection
    - add time filters
    """

    if report_id not in REPORTS:
        raise ValueError(f"Unknown report_id: {report_id}")

    cfg = REPORTS[report_id]

    # --------------------------------------------------
    # ANALYSIS PLAN
    # This is the deterministic instruction set
    # for SQL builder and fact generator
    # --------------------------------------------------
    plan = {
        "report_id": report_id,
        "name": cfg["name"],
        "domain": cfg["domain"],

        # KPIs to compute
        "metrics": cfg["kpis"],

        # dimensions to group by
        "group_by": cfg["group_by"],

        # which facts to build
        "facts": cfg["facts"],

        # charts UI should render
        "charts": cfg["charts"]
    }

    return plan