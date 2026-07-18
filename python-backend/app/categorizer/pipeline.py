"""4-layer categorization: merchant → keyword → embedding → LLM."""

from __future__ import annotations

from dataclasses import asdict, dataclass

from app.categorizer.rules import match_keyword_rule, match_merchant_rule, match_paytm_tag_rule


@dataclass
class CategoryResult:
    category: str
    subcategory: str
    method: str


def categorize_transaction(description: str, amount: float = 0.0) -> dict:
    if float(amount) > 0 and "RECEIVED FROM" in description.upper():
        return asdict(CategoryResult("Income", "UPI Received", "paytm_tag"))

    paytm_tag = match_paytm_tag_rule(description)
    if paytm_tag:
        category, subcategory, method = paytm_tag
        return asdict(CategoryResult(category, subcategory, method))

    merchant = match_merchant_rule(description)
    if merchant:
        category, subcategory, method = merchant
        return asdict(CategoryResult(category, subcategory, method))

    keyword = match_keyword_rule(description)
    if keyword:
        category, subcategory, method = keyword
        return asdict(CategoryResult(category, subcategory, method))

    # Phase 3: embedding similarity against known merchants
    # Phase 3: LLM fallback via Ollama when still unknown
    return asdict(CategoryResult("Miscellaneous", "Unknown", "llm"))
