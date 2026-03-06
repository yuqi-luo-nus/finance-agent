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

    return {
        "revenue_yoy_pct": revenue_yoy,
        "profit_yoy_pct": profit_yoy,
        "comment": _generate_comment(revenue_yoy, profit_yoy)
    }

def _generate_comment(revenue_yoy, profit_yoy):
    comments = []
    if revenue_yoy is not None:
        if revenue_yoy > 10:
            comments.append("Revenue shows strong year-over-year growth.")
        elif revenue_yoy > 0:
            comments.append("Revenue is growing modestly.")
        else:
            comments.append("Revenue growth is weak or negative.")

    if profit_yoy is not None:
        if profit_yoy > 10:
            comments.append("Profitability is improving significantly.")
        elif profit_yoy > 0:
            comments.append("Profitability is improving slightly.")
        else:
            comments.append("Profitability is weakening.")

    return " ".join(comments)