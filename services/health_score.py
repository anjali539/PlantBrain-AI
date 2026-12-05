from services.ai_copilot import ask_ai


def generate_health_score(text):

    prompt = f"""
You are an Industrial Asset Health Expert.

Read the uploaded document.

Return ONLY in this format.

Equipment:
...

Health Score:
(0-100)

Health Status:
Healthy
Warning
Critical

Reasons:
- ...

Immediate Action:
...

Rules:

1. Use only uploaded document.

2. Never guess.

3. If data is insufficient,
say
"Health score estimated from available evidence."

Document

{text}
"""

    return ask_ai(prompt, text)