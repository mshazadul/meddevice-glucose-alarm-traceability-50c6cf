"""A cheap check that a requirement is a sentence a test can fail."""
import re

VAGUE = ["quickly", "fast", "appropriate", "reasonable", "user-friendly",
         "as needed", "and/or", "etc", "robust", "adequate"]


def problems(text):
    found = []
    if len(re.findall(r"\bshall\b", text)) != 1:
        found.append("needs exactly one 'shall'")
    if not re.search(r"\d", text):
        found.append("quotes no number to check against")
    for word in VAGUE:
        if word in text.lower():
            found.append(f"vague word: {word}")
    return found
