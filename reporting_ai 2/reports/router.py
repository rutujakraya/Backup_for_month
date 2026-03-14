from reports.config import REPORTS
import importlib


def generate_report_data(db, report_id, start_date="2024-01-01", end_date="2026-12-31"):
    if report_id not in REPORTS:
        raise ValueError(f"Unknown report_id: {report_id}")

    cfg = REPORTS[report_id]

    # Dynamically import and resolve functions from config
    kpi_mod = importlib.import_module(cfg["kpi_service_module"])
    trend_mod = importlib.import_module(cfg["trend_service_module"])
    table_mod = importlib.import_module(cfg["table_service_module"])
    llm_mod = importlib.import_module("llm.explanation_engine")

    kpi_fn = getattr(kpi_mod, cfg["kpi_service_func"])
    trend_fn = getattr(trend_mod, cfg["trend_service_func"])
    table_fn = getattr(table_mod, cfg["table_service_func"])
    llm_fn = getattr(llm_mod, cfg["llm_service"])

    # Call deterministic services (do not compute metrics here)
    kpis = kpi_fn(db, start_date, end_date)
    trend = trend_fn(db, start_date, end_date)
    table_rows = table_fn(db, start_date, end_date)

    # Build narrative text from LLM service using authoritative data
    llm_text = llm_fn(kpis, trend)

    return {
        "kpis": kpis,
        "trend": trend,
        "table_rows": table_rows,
        "llm_text": llm_text,
    }
