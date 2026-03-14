"""
Chart Generator

Converts fact package → visualization JSON
that UI can render.

NOTE:
We DO NOT generate images here.
We only return chart-ready JSON structure.

All charts are built from the fact package only.
NO additional database queries are performed here.
"""


# --------------------------------------------------
# CHART 1: MONTHLY PURCHASE TREND
# --------------------------------------------------

import math


def _sanitize_list(data, x_key=None, y_key=None):
    """Return a cleaned list of dicts with primitive values only.

    Converts all values to safe types. Filters out NaN/null values in key fields.
    """
    if not isinstance(data, list):
        return []
    cleaned = []
    for row in data:
        if not isinstance(row, dict):
            continue
        new_row = {}
        for k, v in row.items():
            if isinstance(v, (int, float)):
                if isinstance(v, float) and math.isnan(v):
                    new_row[k] = 0
                else:
                    new_row[k] = v
            elif v is None:
                new_row[k] = ""
            else:
                new_row[k] = str(v)
        # always keep the row (sanitization is about type safety, not filtering)
        cleaned.append(new_row)
    return cleaned


def build_monthly_purchase_chart(facts):
    """
    Line chart showing procurement trend over time.
    
    Source: facts.trend
    Purpose: Track purchase quantities month-by-month
    """
    
    trend = facts.get("trend")
    if not trend:
        return None
    
    data = _sanitize_list(trend, x_key="month", y_key="total_purchase_qty")
    if not data:
        return None
    
    return {
        "type": "line",
        "title": "Monthly Purchase Trend",
        "description": "Total purchase quantity by month",
        "x": "month",
        "y": "total_purchase_qty",
        "data": data
    }


# --------------------------------------------------
# CHART 2: VENDOR PURCHASE DISTRIBUTION (HORIZONTAL BAR)
# --------------------------------------------------

def build_vendor_bar_chart(facts):
    """
    Horizontal bar chart showing vendor purchase volumes.
    
    Source: facts.distributions.vendor
    Purpose: Compare supplier contribution
    """
    
    vendor_data = facts.get("distributions", {}).get("vendor", [])
    if not vendor_data:
        return None
    
    cleaned = _sanitize_list(vendor_data, x_key="total_purchase_qty", y_key="vendor")
    if not cleaned:
        return None
    
    # Sort by quantity (descending)
    sorted_vendors = sorted(cleaned, key=lambda x: x.get("total_purchase_qty", 0), reverse=True)
    
    return {
        "type": "horizontal_bar",
        "title": "Vendor Purchase Distribution",
        "description": "Total purchase quantity by vendor",
        "x": "total_purchase_qty",
        "y": "vendor",
        "data": sorted_vendors
    }


# --------------------------------------------------
# CHART 3: VENDOR SHARE (DONUT)
# --------------------------------------------------

def build_vendor_donut_chart(facts):
    """
    Donut chart showing vendor market share.
    
    Source: facts.distributions.vendor
    Purpose: Visualize percentage contribution per vendor
    """
    
    vendor_data = facts.get("distributions", {}).get("vendor", [])
    if not vendor_data:
        return None

    # aggregate in case raw rows are provided
    agg = {}
    for row in vendor_data:
        key = row.get("vendor")
        qty = float(row.get("total_purchase_qty", 0) or 0)
        if key in agg:
            agg[key] += qty
        else:
            agg[key] = qty

    rows = [{"vendor": k, "total_purchase_qty": v} for k, v in agg.items()]
    cleaned = _sanitize_list(rows, x_key="total_purchase_qty", y_key="vendor")
    if not cleaned:
        return None

    total = sum(v.get("total_purchase_qty", 0) for v in cleaned)
    if total == 0:
        return None

    # add percentage if desired (not required by UI but useful)
    vendor_with_pct = []
    for v in cleaned:
        pct = round((v.get("total_purchase_qty", 0) / total) * 100, 2)
        vendor_with_pct.append({
            "vendor": v.get("vendor", "Unknown"),
            "total_purchase_qty": v.get("total_purchase_qty", 0),
            "percentage": pct,
        })

    # conform to spec: dimension & metric keys
    return {
        "type": "donut",
        "title": "Vendor Market Share",
        "dimension": "vendor",
        "metric": "total_purchase_qty",
        "data": vendor_with_pct,
    }


# --------------------------------------------------
# CHART 4: DEPARTMENT ISSUANCE (BAR)
# --------------------------------------------------

def build_department_chart(facts):
    """
    Bar chart showing material consumption by department.
    
    Source: facts.distributions.department
    Purpose: Identify heavy consuming departments
    """
    
    dept_data = facts.get("distributions", {}).get("department", [])
    if not dept_data:
        return None
    
    cleaned = _sanitize_list(dept_data, x_key="total_issued_qty", y_key="department")
    if not cleaned:
        return None
    
    # Sort by quantity (descending)
    sorted_depts = sorted(cleaned, key=lambda x: x.get("total_issued_qty", 0), reverse=True)
    
    return {
        "type": "bar",
        "title": "Department-wise Issuance",
        "description": "Total material issued to each department",
        "x": "department",
        "y": "total_issued_qty",
        "data": sorted_depts
    }


# --------------------------------------------------
# CHART 5: STORE STOCK DISTRIBUTION (DONUT)
# --------------------------------------------------

def build_store_donut_chart(facts):
    """
    Donut chart showing stock distribution across stores.
    
    Source: facts.distributions.store
    Purpose: Visualize inventory spread
    """
    
    store_data = facts.get("distributions", {}).get("store", [])
    if not store_data:
        return None

    # aggregate by store name in case of raw rows
    agg = {}
    for row in store_data:
        key = row.get("store")
        qty = float(row.get("current_stock", 0) or 0)
        if key in agg:
            agg[key] += qty
        else:
            agg[key] = qty

    rows = [{"store": k, "current_stock": v} for k, v in agg.items()]
    cleaned = _sanitize_list(rows, x_key="current_stock", y_key="store")
    if not cleaned:
        return None

    total = sum(s.get("current_stock", 0) for s in cleaned)
    if total == 0:
        return None

    store_with_pct = []
    for s in cleaned:
        pct = round((s.get("current_stock", 0) / total) * 100, 2)
        store_with_pct.append({
            "store": s.get("store", "Unknown"),
            "current_stock": s.get("current_stock", 0),
            "percentage": pct,
        })

    return {
        "type": "donut",
        "title": "Store Stock Distribution",
        "dimension": "store",
        "metric": "current_stock",
        "data": store_with_pct,
    }


# --------------------------------------------------
# CHART 6: STOCK RANGE (BAR)
# --------------------------------------------------

def build_stock_range_chart(facts):
    """
    Bar chart visualizing minimum vs maximum stock levels.
    
    Source: facts.kpis
    Purpose: Show stock level range and risk
    """
    
    kpis = facts.get("kpis", {})
    lowest = float(kpis.get("lowest_stock", 0) or 0)
    highest = float(kpis.get("highest_stock", 0) or 0)
    current = float(kpis.get("current_stock", 0) or 0)
    
    if lowest == 0 and highest == 0:
        return None
    
    data = []
    if lowest is not None:
        data.append({"level_type": "Minimum Stock", "quantity": lowest, "color": "#ff6b6b"})
    if current is not None:
        data.append({"level_type": "Current Stock", "quantity": current, "color": "#4ecdc4"})
    if highest is not None:
        data.append({"level_type": "Maximum Stock", "quantity": highest, "color": "#95e1d3"})
    
    return {
        "type": "bar",
        "title": "Stock Level Range",
        "description": "Minimum, current, and maximum stock levels",
        "x": "level_type",
        "y": "quantity",
        "data": data
    }


# --------------------------------------------------
# MAIN CHART BUILDER
# --------------------------------------------------

def build_all_charts(facts):
    """
    Build all 6 charts from fact package.
    
    Returns list of chart JSON objects ready for UI rendering.
    
    IMPORTANT:
    - Charts are built from facts only
    - NO database queries performed here
    - Future charts: add new builder functions above
    - Then call them here in sequence
    """
    
    charts = []
    
    # Chart 1: Monthly trend
    monthly_chart = build_monthly_purchase_chart(facts)
    if monthly_chart:
        charts.append(monthly_chart)
    
    # Chart 2: Vendor bar
    vendor_bar = build_vendor_bar_chart(facts)
    if vendor_bar:
        charts.append(vendor_bar)
    
    # Chart 3: Vendor donut
    vendor_donut = build_vendor_donut_chart(facts)
    if vendor_donut:
        charts.append(vendor_donut)
    
    # Chart 4: Department bar
    dept_chart = build_department_chart(facts)
    if dept_chart:
        charts.append(dept_chart)
    
    # Chart 5: Store donut
    store_donut = build_store_donut_chart(facts)
    if store_donut:
        charts.append(store_donut)
    
    # Chart 6: Stock range
    stock_range = build_stock_range_chart(facts)
    if stock_range:
        charts.append(stock_range)
    
    return charts


# --------------------------------------------------
# LEGACY FUNCTION (for backward compatibility)
# --------------------------------------------------

def build_visualizations(plan, facts):
    """
    Legacy function that calls build_all_charts.
    
    Kept for backward compatibility with existing code.
    New code should use build_all_charts() directly.
    """
    return build_all_charts(facts)


# --------------------------------------------------
# FUTURE CHART EXTENSIONS
# --------------------------------------------------

# To add new charts for future reports:
# 1. Create a new function: def build_<chart_name>_chart(facts)
# 2. Add it to the build_all_charts() function
# 3. Update reports/config.py to reference the new chart
#
# Example for future report:
#
# def build_inventory_turnover_chart(facts):
#     """Chart showing inventory turnover rate"""
#     ...
#
# def build_vendor_price_chart(facts):
#     """Chart showing average price by vendor"""
#     ...
