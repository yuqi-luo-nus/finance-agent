def safe_growth(current, previous):
    if previous in [0, None]:
        return None
    return round((current - previous) / previous * 100, 2)

def analyze_metrics(metrics: dict) -> dict:
    revenue_current = metrics.get("revenue_current")
    revenue_previous = metrics.get("revenue_previous")
    profit_current = metrics.get("profit_current")
    profit_previous = metrics.get("profit_previous")

    revenue_yoy = safe_growth(revenue_current, revenue_previous)
    profit_yoy = safe_growth(profit_current, profit_previous)

    comments = []
    if revenue_yoy is not None:
        comments.append(f"Revenue YoY: {revenue_yoy}%")
    else:
        comments.append("Revenue YoY: unavailable")

    if profit_yoy is not None:
        comments.append(f"Profit YoY: {profit_yoy}%")
    else:
        comments.append("Profit YoY: unavailable")

    return {
        "revenue_yoy_pct": revenue_yoy,
        "profit_yoy_pct": profit_yoy,
        "comment": " | ".join(comments)
    }
