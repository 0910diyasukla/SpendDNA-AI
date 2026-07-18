from __future__ import annotations

import re
from collections import Counter, defaultdict
from datetime import datetime
from typing import Any


def _month_key(txn: dict[str, Any]) -> str:
    raw = txn.get("txn_date") or txn.get("date")
    if not raw:
        return "Unknown"
    if isinstance(raw, str):
        for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y", "%m/%d/%Y"):
            try:
                return datetime.strptime(raw, fmt).strftime("%Y-%m")
            except ValueError:
                continue
    return "Unknown"


def _merchant_name(txn: dict[str, Any]) -> str:
    text = (txn.get("description_masked") or txn.get("description") or "Unknown").strip()
    match = re.match(
        r"^(?:Paid to|Received from|Money sent to)\s+(.+?)(?:\s+\(Ref|\s+\||\s+Tag:|$)",
        text,
        re.IGNORECASE,
    )
    if match:
        return match.group(1).strip()[:32]
    return text.split()[0][:24] if text else "Unknown"


def _txn_dedupe_key(txn: dict[str, Any]) -> tuple:
    text = str(txn.get("description") or txn.get("description_masked") or "")
    ref = re.search(r"Ref (\d+)", text)
    if ref:
        return ("ref", ref.group(1))
    return (
        str(txn.get("txn_date") or txn.get("date")),
        round(float(txn.get("amount", 0)), 2),
        text[:48],
    )


def detect_anomalies(transactions: list[dict[str, Any]]) -> list[dict[str, Any]]:
    if not transactions:
        return []

    by_category: dict[str, list[float]] = defaultdict(list)
    for txn in transactions:
        amount = float(txn.get("amount", 0))
        if amount < 0:
            by_category[txn.get("category") or "Miscellaneous"].append(abs(amount))

    category_avg = {
        cat: sum(values) / len(values) for cat, values in by_category.items() if values
    }

    flagged: list[dict[str, Any]] = []
    seen: Counter[tuple[str, float]] = Counter()

    for txn in transactions:
        amount = float(txn.get("amount", 0))
        reasons: list[str] = []
        cat = txn.get("category") or "Miscellaneous"
        avg = category_avg.get(cat, 0)

        if amount < 0 and avg > 0 and abs(amount) > avg * 3:
            reasons.append(f"3× above average {cat} spend")

        key = _txn_dedupe_key(txn)
        seen[key] += 1
        if seen[key] >= 2:
            reasons.append("Possible duplicate transaction")

        if reasons:
            updated = {**txn, "is_anomaly": True, "anomaly_reasons": reasons}
            flagged.append(updated)
            txn["is_anomaly"] = True
            txn["anomaly_reasons"] = reasons

    return flagged


def build_dashboard_payload(transactions: list[dict[str, Any]]) -> dict[str, Any]:
    detect_anomalies(transactions)

    debits = [abs(float(t["amount"])) for t in transactions if float(t.get("amount", 0)) < 0]
    credits = [float(t["amount"]) for t in transactions if float(t.get("amount", 0)) > 0]

    total_spend = sum(debits)
    total_income = sum(credits)

    by_category: dict[str, float] = defaultdict(float)
    by_month_spend: dict[str, float] = defaultdict(float)
    by_month_income: dict[str, float] = defaultdict(float)
    merchants: Counter[str] = Counter()

    for txn in transactions:
        amount = float(txn.get("amount", 0))
        month = _month_key(txn)
        if amount < 0:
            cat = txn.get("category") or "Miscellaneous"
            by_category[cat] += abs(amount)
            by_month_spend[month] += abs(amount)
            merchants[_merchant_name(txn)] += abs(amount)
        elif amount > 0:
            by_month_income[month] += amount

    category_breakdown = [
        {"category": cat, "amount": round(amt, 2)}
        for cat, amt in sorted(by_category.items(), key=lambda x: x[1], reverse=True)
    ]

    months = sorted(set(by_month_spend) | set(by_month_income))
    monthly_trends = [
        {
            "month": month,
            "spend": round(by_month_spend.get(month, 0), 2),
            "income": round(by_month_income.get(month, 0), 2),
        }
        for month in months
        if month != "Unknown"
    ]

    top_merchants = [
        {"merchant": name, "amount": round(amt, 2)}
        for name, amt in merchants.most_common(8)
    ]

    anomalies = [t for t in transactions if t.get("is_anomaly")]

    return {
        "snapshot": {
            "total_spend": round(total_spend, 2),
            "total_income": round(total_income, 2),
            "transaction_count": len(transactions),
            "anomaly_count": len(anomalies),
        },
        "category_breakdown": category_breakdown,
        "monthly_trends": monthly_trends,
        "income_vs_expense": [
            {"name": "Income", "value": round(total_income, 2)},
            {"name": "Expense", "value": round(total_spend, 2)},
        ],
        "top_merchants": top_merchants,
        "anomalies": anomalies[:20],
        "transactions": transactions[:100],
    }
