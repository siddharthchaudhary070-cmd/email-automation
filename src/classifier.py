# src/classifier.py
import re

CATEGORY_KEYWORDS = {
    "password_reset": [
        r"forgot.*password", r"reset.*password", r"can'?t log in", r"cannot log in",
        r"password reset", r"reset my password"
    ],
    "account_access": [
        r"account locked", r"can't access my account", r"cannot access", r"access denied",
        r"login issue", r"unable to login"
    ],
    "billing": [
        r"bill", r"invoice", r"payment", r"charged", r"refund", r"subscription", r"price"
    ],
    "feature_request": [
        r"feature request", r"would be great if", r"please add", r"can you add", r"suggestion"
    ]
}

def classify(text: str) -> dict:
    """
    Very small rule-based classifier.
    Returns a dict: {"category": <category>, "score": <0.0-1.0>}
    """
    if not text:
        return {"category": "other", "score": 0.0}

    text_lower = text.lower()
    for cat, patterns in CATEGORY_KEYWORDS.items():
        for p in patterns:
            if re.search(p, text_lower):
                return {"category": cat, "score": 0.9}

    # fallback: very simple heuristic
    if len(text_lower) < 40:
        return {"category": "other", "score": 0.2}

    return {"category": "other", "score": 0.1}
