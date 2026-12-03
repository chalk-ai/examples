"""A stand-in for a third-party risk-scoring API.

A real vendor client would make an HTTP request here. This mock returns a
score from the merchant category, so the tutorial runs without an account
with a vendor. The same inputs always return the same score.
"""

import hashlib

CATEGORY_RISK = {
    "gift_cards": 0.7,
    "crypto": 0.75,
    "electronics": 0.5,
    "digital": 0.3,
    "charity": 0.3,
}


def get_risk_score(email: str, merchant_category: str) -> dict:
    base = CATEGORY_RISK.get(merchant_category, 0.1)
    # Add up to 0.1 that depends on the customer, the way a real score would vary.
    jitter = int(hashlib.sha256(email.encode()).hexdigest()[:4], 16) / 0xFFFF * 0.1
    return {"score": round(min(base + jitter, 1.0), 3), "model_version": "mock-1"}
