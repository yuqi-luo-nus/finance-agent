def fact_check_metrics(metrics: dict, raw_results: list) -> dict:
    evidence_text = " ".join(
        [
            (item.get("content") or "") + " " + (item.get("title") or "")
            for item in raw_results
        ]
    ).lower()

    checked = {}
    for key, value in metrics.items():
        if value is None:
            checked[key] = {"value": value, "verified": False}
            continue

        value_str = str(value).lower()
        checked[key] = {
            "value": value,
            "verified": value_str in evidence_text
        }

    all_verified = all(v["verified"] for v in checked.values() if v["value"] is not None)

    return {
        "items": checked,
        "all_verified": all_verified
    }