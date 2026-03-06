def fact_check_metrics(metrics: dict, raw_results: list) -> dict:
    evidence_text = " ".join(
        [
            (item.get("title") or "") + " " + (item.get("content") or "")
            for item in raw_results
        ]
    ).lower()

    checked = {}
    for key, value in metrics.items():
        if key in ["guidance", "key_risks"]:
            continue

        if value is None:
            checked[key] = {"value": value, "verified": False}
            continue

        checked[key] = {
            "value": value,
            "verified": str(value).lower() in evidence_text
        }

    all_verified = all(item["verified"] for item in checked.values() if item["value"] is not None)

    return {
        "items": checked,
        "all_verified": all_verified
    }
