"""
PII Detector — lightweight regex-based implementation.
Replaces presidio-analyzer which is too large for serverless (500MB+).
Detects and redacts: emails, phone numbers, credit cards.
"""
import re

PII_PATTERNS = [
    ("EMAIL_ADDRESS",  r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+"),
    ("CREDIT_CARD",    r"\b(?:\d[ -]?){13,16}\b"),
    ("SSN",            r"\b\d{3}-\d{2}-\d{4}\b"),
    # Last, because it also matches the two above and would label them as phone numbers
    ("PHONE_NUMBER",   r"(\+?\d[\d\s\-().]{7,}\d)"),
]


def check_and_redact_pii(text: str) -> dict:
    """
    Detects PII via regex and redacts it. The original values are not returned,
    because the result is saved and sent back to the browser.
    Returns: {passed, has_pii, redacted_text, reason}
    """
    redacted = text
    found_types: list[str] = []

    for entity_type, pattern in PII_PATTERNS:
        new_text, n = re.subn(pattern, f"[{entity_type}_REDACTED]", redacted)
        if n > 0:
            found_types.append(entity_type)
            redacted = new_text

    if not found_types:
        return {
            "passed": True,
            "has_pii": False,
            "redacted_text": text,
            "reason": "No PII detected.",
        }

    return {
        "passed": True,
        "has_pii": True,
        "redacted_text": redacted,
        "reason": f"PII detected and redacted: {', '.join(found_types)}.",
    }
