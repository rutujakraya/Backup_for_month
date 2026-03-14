"""
SQL queries for Purchase Quantity Trend report
"""

# ============================================================
# KPI 1 — TOTAL QUANTITY OVERVIEW
# Purchased, Issued, Current Stock
# ============================================================

TOTAL_PURCHASE_QUANTITY = """
SELECT
    COALESCE(SUM(requested_quantity),0) AS total_purchase
FROM po_items
WHERE item_id = :item_id
AND is_deleted = false
"""


TOTAL_ISSUED_QUANTITY = """
SELECT
    COALESCE(SUM(issue_quantity),0) AS total_issued
FROM item_issuance
WHERE item_id = :item_id
"""


CURRENT_STOCK = """
SELECT
    COALESCE(SUM(current_stock),0) AS current_stock
FROM inventory
WHERE item_id = :item_id
"""


# ============================================================
# KPI 2 — VENDOR WISE PURCHASE
# ============================================================

VENDOR_WISE_PURCHASE = """
SELECT
    p.vendor_id,
    SUM(pi.requested_quantity) AS total_quantity
FROM po_items pi
JOIN po p ON p.id = pi.parent_po_id
WHERE pi.item_id = :item_id
GROUP BY p.vendor_id
ORDER BY total_quantity DESC
"""


# ============================================================
# KPI 3 — LOWEST & HIGHEST STOCK LEVEL
# ============================================================

STOCK_LEVEL_RANGE = """
SELECT
    MIN(current_stock) AS lowest_stock,
    MAX(current_stock) AS highest_stock
FROM inventory
WHERE item_id = :item_id
"""


# ============================================================
# KPI 4 — DEPARTMENT WISE ISSUANCE
# ============================================================

DEPARTMENT_WISE_ISSUANCE = """
SELECT
    d.department_name,
    SUM(ii.issue_quantity) AS total_quantity
FROM item_issuance ii
JOIN departments d ON d.id = ii.department_id
WHERE ii.item_id = :item_id
GROUP BY d.department_name
ORDER BY total_quantity DESC
"""


# ============================================================
# KPI 5 — STORE WISE STOCK DISTRIBUTION
# ============================================================

STORE_WISE_STOCK = """
SELECT
    s.store_name,
    SUM(i.current_stock) AS total_stock
FROM inventory i
JOIN stores s ON s.id = i.store_id
WHERE i.item_id = :item_id
GROUP BY s.store_name
ORDER BY total_stock DESC
"""


# ============================================================
# KPI 6 — MONTHLY INCOMING PURCHASE QUANTITY
# ============================================================

MONTHLY_PURCHASE_TREND = """
SELECT
    DATE_TRUNC('month', p.created_at) AS month,
    SUM(pi.requested_quantity) AS total_quantity
FROM po_items pi
JOIN po p ON p.id = pi.parent_po_id
WHERE pi.item_id = :item_id
GROUP BY DATE_TRUNC('month', p.created_at)
ORDER BY month
"""