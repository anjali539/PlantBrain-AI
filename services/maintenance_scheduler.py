from services.ai_copilot import ask_ai


def generate_schedule(text):

    prompt = f"""
You are an Industrial Maintenance Planner.

Read the maintenance report carefully.

Return ONLY in this format.

Equipment:
...

Current Health:
Healthy / Warning / Critical

Next Inspection:
...

Maintenance Due:
...

Priority:
Low / Medium / High

Rules

1. Read only uploaded document.

2. Never guess exact dates.

3. If no date is present,
use

Within 3 Days

Within 7 Days

Within 30 Days

according to severity.

Document

{text}
"""

    return ask_ai(prompt, text)