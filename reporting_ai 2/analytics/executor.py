"""
SQL Executor

Responsible for executing SQL queries and returning
clean Python dictionaries.

ALL database queries in the reporting engine
should go through this file.

If database connection method changes in future,
only this file needs modification.
"""

from sqlalchemy import text
from db.database import engine


def run_query(sql: str):
    """
    Execute SQL and return list of dictionaries.

    Example output:
    [
        {"month": "2026-01-01", "total_purchase_qty": 120},
        {"month": "2026-02-01", "total_purchase_qty": 95}
    ]
    """

    with engine.connect() as conn:
        result = conn.execute(text(sql))

        rows = []
        for r in result:
            rows.append(dict(r._mapping))

    return rows


# --------------------------------------------------
# FUTURE EXTENSIONS
# --------------------------------------------------

# If future reports require parameterized SQL,
# create a new method below.

# def run_query_params(sql, params):
#     with engine.connect() as conn:
#         result = conn.execute(text(sql), params)
#         return [dict(r._mapping) for r in result]