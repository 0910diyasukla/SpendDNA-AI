"""Layer 1–2: merchant + keyword rules (fast path)."""

from __future__ import annotations

import re

MERCHANT_RULES: dict[str, tuple[str, str]] = {
    "SWIGGY": ("Food", "Food Delivery"),
    "ZOMATO": ("Food", "Food Delivery"),
    "AMAZON": ("Shopping", "Amazon"),
    "FLIPKART": ("Shopping", "Flipkart"),
    "MYNTRA": ("Shopping", "Fashion"),
    "AJIO": ("Shopping", "Fashion"),
    "UBER": ("Travel", "Uber"),
    "OLA": ("Travel", "Ola"),
    "IRCTC": ("Travel", "Railway"),
    "NETFLIX": ("Entertainment", "Netflix"),
    "SPOTIFY": ("Entertainment", "Spotify"),
    "PRIME": ("Entertainment", "Prime"),
    "BOOKMYSHOW": ("Entertainment", "BookMyShow"),
    "COURSERA": ("Education", "Coursera"),
    "UDEMY": ("Education", "Udemy"),
    "AIRTEL": ("Bills", "Mobile"),
    "JIO": ("Bills", "Mobile"),
    "BESCOM": ("Bills", "Electricity"),
    "ACT FIBERNET": ("Bills", "Internet"),
    "SALARY": ("Income", "Salary"),
    "ATM": ("Miscellaneous", "ATM"),
    "PETROLEUM": ("Travel", "Fuel"),
    "ANGEL ONE": ("Finance", "Investment"),
    "ISKCON": ("Personal", "Donation"),
    "HAPPY FOOD": ("Food", "Restaurant"),
    "ANNA PURNA": ("Food", "Grocery"),
}

PAYTM_TAG_RULES: dict[str, tuple[str, str]] = {
    "FUEL": ("Travel", "Fuel"),
    "GROCERIES": ("Food", "Grocery"),
    "FOOD": ("Food", "Restaurant"),
    "ENTERTAINMENT": ("Entertainment", "General"),
    "MONEY TRANSFER": ("Finance", "Transfer"),
    "MONEY RECEIVED": ("Income", "UPI Received"),
    "FINANCIAL SERVICES": ("Finance", "Investment"),
}

KEYWORD_RULES: list[tuple[str, str, str]] = [
    ("PETROL", "Travel", "Fuel"),
    ("DIESEL", "Travel", "Fuel"),
    ("FUEL", "Travel", "Fuel"),
    ("PHARMACY", "Health", "Pharmacy"),
    ("HOSPITAL", "Health", "Hospital"),
    ("INSURANCE", "Health", "Insurance"),
    ("SIP", "Finance", "SIP"),
    ("MUTUAL FUND", "Finance", "Mutual Funds"),
    ("EMI", "Finance", "Loan EMI"),
    ("CREDIT CARD", "Finance", "Credit Card"),
    ("GROCERY", "Food", "Grocery"),
    ("CAFE", "Food", "Cafe"),
    ("RESTAURANT", "Food", "Restaurant"),
    ("GYM", "Personal", "Gym"),
    ("SALON", "Personal", "Salon"),
    ("REFUND", "Income", "Refund"),
    ("INTEREST", "Income", "Interest"),
    ("DIVIDEND", "Income", "Dividend"),
]


def match_paytm_tag_rule(description: str) -> tuple[str, str, str] | None:
    upper = description.upper()
    tag_match = re.search(r"TAG:\s*([^|()]+)", upper)
    if tag_match:
        tag = tag_match.group(1).strip()
        for label, (category, subcategory) in PAYTM_TAG_RULES.items():
            if label in tag:
                return category, subcategory, "paytm_tag"
    for label, (category, subcategory) in PAYTM_TAG_RULES.items():
        if f"#{label}" in upper or f"TAG: {label}" in upper:
            return category, subcategory, "paytm_tag"
    return None


def match_merchant_rule(description: str) -> tuple[str, str, str] | None:
    upper = description.upper()
    for merchant, (category, subcategory) in MERCHANT_RULES.items():
        if merchant in upper:
            return category, subcategory, "merchant_rule"
    return None


def match_keyword_rule(description: str) -> tuple[str, str, str] | None:
    upper = description.upper()
    for keyword, category, subcategory in KEYWORD_RULES:
        if keyword in upper:
            return category, subcategory, "keyword_rule"
    return None
