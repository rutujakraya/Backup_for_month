"""
SQL Builder

Converts an analysis plan → deterministic SQL queries.

It reads:
- KPI SQL from metrics_registry
- Dimensions for grouping
- Specific query templates for reports
"""

from analytics.metrics_registry import METRICS_SQL, DIMENSIONS


# --------------------------------------------------
# SPECIFIC SQL QUERY TEMPLATES
# --------------------------------------------------
# These are the DETERMINISTIC SQL queries
# for specific reports. Add new reports here.
# --------------------------------------------------

def get_kpi_query(item_id: str) -> str:
    """
    KPI Query for Purchase Quantity Trend Report
    
    Computes:
    - total_purchase_qty = SUM(po_items.requested_quantity)
    - total_issued_qty = SUM(item_issuance.issue_quantity)
    - current_stock = SUM(latest inventory per store)
    - lowest_stock = MIN(all historical inventory.current_stock)
    - highest_stock = MAX(all historical inventory.current_stock)
    
    RULE: KPIs MUST NOT use GROUP BY (they are global totals)
    SEPARATE: Each metric computed independently to avoid Cartesian products
    """
    return f"""
    SELECT
        (SELECT SUM(pi.requested_quantity) FROM po_items pi WHERE pi.item_id = '{item_id}') AS total_purchase_qty,
        (SELECT COALESCE(SUM(ii.issue_quantity), 0) FROM item_issuance ii WHERE ii.item_id = '{item_id}') AS total_issued_qty,
        (SELECT COALESCE(SUM(current_stock), 0) FROM (
            SELECT DISTINCT ON (store_id) current_stock FROM inventory WHERE item_id = '{item_id}' ORDER BY store_id, last_updated DESC
        ) AS latest) AS current_stock,
        (SELECT MIN(current_stock) FROM inventory WHERE item_id = '{item_id}') AS lowest_stock,
        (SELECT MAX(current_stock) FROM inventory WHERE item_id = '{item_id}') AS highest_stock
    """


def get_monthly_trend_query(item_id: str) -> str:
    """
    Monthly Trend Query for Purchase Quantity Trend Report
    
    Shows monthly purchase quantity over time.
    Grouped by month.
    
    Output: month, total_purchase_qty
    """
    return f"""
    SELECT
        DATE_TRUNC('month', p.created_at) AS month,
        SUM(pi.requested_quantity) AS total_purchase_qty
    FROM po_items pi
    JOIN po p ON p.id = pi.parent_po_id
    WHERE pi.item_id = '{item_id}'
    GROUP BY DATE_TRUNC('month', p.created_at)
    ORDER BY month
    """


def get_vendor_purchase_query(item_id: str) -> str:
    """
    Vendor Purchase Distribution Query
    
    Shows breakdown of purchases by vendor.
    
    Output: vendor, total_purchase_qty
    
    Future KPIs to add here:
    - avg_purchase_price
    - purchase_count
    - vendor_reliability_score
    """
    return f"""
    SELECT
        p.vendor_id AS vendor,
        SUM(pi.requested_quantity) AS total_purchase_qty
    FROM po_items pi
    JOIN po p ON p.id = pi.parent_po_id
    WHERE pi.item_id = '{item_id}'
    GROUP BY p.vendor_id
    """


def get_department_issuance_query(item_id: str) -> str:
    """
    Department Issuance Distribution Query
    
    Shows breakdown of issuances by department.
    
    Output: department, total_issued_qty
    
    Future KPIs to add here:
    - avg_issue_qty_per_month
    - department_efficiency_score
    """
    return f"""
    SELECT
        d.department_name AS department,
        SUM(ii.issue_quantity) AS total_issued_qty
    FROM item_issuance ii
    JOIN departments d ON d.id = ii.department_id
    WHERE ii.item_id = '{item_id}'
    GROUP BY d.department_name
    """


def get_store_stock_query(item_id: str) -> str:
    """
    Store Stock Distribution Query
    
    Shows CURRENT (latest) stock levels by store.
    Uses DISTINCT ON to get the most recent inventory record per store.
    
    Output: store, current_stock
    
    Future KPIs to add here:
    - storage_cost
    - stock_age
    - stock_turnover_rate
    """
    return f"""
    SELECT
        s.store_name AS store,
        inv.current_stock
    FROM (
        SELECT DISTINCT ON (store_id)
            store_id,
            current_stock
        FROM inventory
        WHERE item_id = '{item_id}'
        ORDER BY store_id, last_updated DESC
    ) inv
    JOIN stores s ON s.id = inv.store_id
    ORDER BY inv.current_stock DESC
    """


# --------------------------------------------------
# GENERIC SQL BUILDER (for future flexible reports)
# --------------------------------------------------

def build_sql(plan, item_id=None):
    """
    Build SQL query based on analysis plan.

    plan comes from reasoning/planner.py
    """

    metrics = plan["metrics"]
    group_by = plan["group_by"]

    select_parts = []

    # --------------------------------------------------
    # KPI SQL
    # --------------------------------------------------
    # If new KPI added in reports/config.py,
    # its SQL must exist in metrics_registry.py
    # --------------------------------------------------
    for m in metrics:
        if m not in METRICS_SQL:
            raise ValueError(f"KPI SQL missing for metric: {m}")
        select_parts.append(METRICS_SQL[m])

    # --------------------------------------------------
    # GROUP BY DIMENSIONS
    # --------------------------------------------------
    group_fields = []
    for g in group_by:
        if g in DIMENSIONS:
            field = DIMENSIONS[g]
            select_parts.insert(0, f"{field} AS {g}")
            group_fields.append(field)

    select_clause = ", ".join(select_parts)

    # --------------------------------------------------
    # BASE TABLES
    # Change here if schema evolves
    # --------------------------------------------------
    sql = f"""
    SELECT {select_clause}
    FROM po_items pi
    LEFT JOIN po p ON p.id = pi.parent_po_id
    LEFT JOIN item_issuance ii ON ii.item_id = pi.item_id
    LEFT JOIN inventory inv ON inv.item_id = pi.item_id
    LEFT JOIN stores s ON s.id = inv.store_id
    LEFT JOIN departments d ON d.id = ii.department_id
    """

    # --------------------------------------------------
    # FILTERS
    # --------------------------------------------------
    if item_id:
        sql += f" WHERE pi.item_id = '{item_id}' "

    # --------------------------------------------------
    # GROUPING
    # --------------------------------------------------
    if group_fields:
        group_sql = ", ".join(group_fields)
        sql += f" GROUP BY {group_sql}"

    return sql