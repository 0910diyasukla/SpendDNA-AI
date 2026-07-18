"""Insights + financial health score with anomaly detection and optional Ollama copy."""

from __future__ import annotations

from collections import defaultdict

from app.analytics.aggregates import detect_anomalies
from app.llm.ollama import chat_completion, ollama_available
from app.masking.pii import mask_sensitive_text


def build_basic_insights(transactions: list[dict]) -> list[dict]:
    if not transactions:
        return [
            {
                "insight_type": "empty",
                "title": "No transactions yet",
                "body": "Upload a bank statement PDF to generate insights.",
                "severity": "info",
            }
        ]

    detect_anomalies(transactions)

    by_category: dict[str, float] = defaultdict(float)
    debits = 0.0
    credits = 0.0
    for txn in transactions:
        amount = float(txn.get("amount", 0))
        if amount < 0:
            debits += abs(amount)
            by_category[txn.get("category") or "Miscellaneous"] += abs(amount)
        else:
            credits += amount

    insights: list[dict] = []

    if by_category:
        top_cat, top_amt = max(by_category.items(), key=lambda x: x[1])
        share = (top_amt / debits * 100) if debits else 0
        insights.append(
            {
                "insight_type": "top_category",
                "title": f"Highest spend: {top_cat}",
                "body": (
                    f"You spent ₹{top_amt:,.0f} on {top_cat} "
                    f"({share:.0f}% of total expenses)."
                ),
                "severity": "info",
            }
        )

    savings = credits - debits
    if savings > 0:
        insights.append(
            {
                "insight_type": "savings",
                "title": "Positive cash flow",
                "body": f"Income exceeded expenses by ₹{savings:,.0f} in this statement.",
                "severity": "positive",
            }
        )
    elif debits > credits:
        insights.append(
            {
                "insight_type": "overspend",
                "title": "Expenses exceed income",
                "body": f"Spending exceeded income by ₹{abs(savings):,.0f}. Review discretionary categories.",
                "severity": "warning",
            }
        )

    anomalies = [t for t in transactions if t.get("is_anomaly")]
    if anomalies:
        insights.append(
            {
                "insight_type": "anomaly",
                "title": f"{len(anomalies)} unusual transaction(s)",
                "body": (
                    "Detected large or duplicate spends. Check the Unusual Transactions section."
                ),
                "severity": "warning",
                "metadata": {"count": len(anomalies)},
            }
        )

    return insights


async def enrich_insights_with_llm(
    insights: list[dict],
    transactions: list[dict],
) -> list[dict]:
    if not transactions or not await ollama_available():
        return insights

    summary_lines = []
    for txn in transactions[:15]:
        summary_lines.append(
            mask_sensitive_text(
                f"{txn.get('category')}: ₹{abs(float(txn.get('amount', 0))):,.0f}"
            )
        )

    prompt = (
        "Write one concise financial insight (2 sentences max) based on these "
        f"masked category totals:\n- " + "\n- ".join(summary_lines)
    )
    narrative = await chat_completion(
        "You write short, actionable personal finance insights. No PII.",
        prompt,
    )
    if narrative:
        insights.append(
            {
                "insight_type": "ai_narrative",
                "title": "AI insight",
                "body": narrative.strip(),
                "severity": "info",
            }
        )
    return insights


def compute_health_score(transactions: list[dict]) -> dict:
    debits = [abs(float(t["amount"])) for t in transactions if float(t.get("amount", 0)) < 0]
    credits = [float(t["amount"]) for t in transactions if float(t.get("amount", 0)) > 0]
    anomalies = [t for t in transactions if t.get("is_anomaly")]

    income = sum(credits) or 1.0
    expense = sum(debits)
    savings_rate = max(0.0, min(1.0, (income - expense) / income))

    anomaly_penalty = min(12.0, len(anomalies) * 3.0)
    trend_score = 8.0 if expense <= income else 3.0

    components = {
        "savings": round(savings_rate * 30, 1),
        "budget": 14.0 if expense <= income * 0.8 else 8.0,
        "income_stability": 12.0 if credits else 4.0,
        "recurring_bills": 8.0,
        "anomalies": round(12.0 - anomaly_penalty, 1),
        "expense_trend": trend_score,
    }
    score = int(round(sum(components.values())))
    label = (
        "Excellent"
        if score >= 80
        else "Good"
        if score >= 65
        else "Fair"
        if score >= 50
        else "Needs attention"
    )
    return {"score": score, "label": label, "components": components}
