from services.ai_copilot import ask_ai


def compliance_report(text):

    prompt = f"""
You are a Senior Industrial Compliance Auditor.

Read the uploaded document.

Return ONLY in this format.

Overall Compliance Score:
...

Critical Compliance Issues:
...

Business Impact:
...

Recommended Actions:
...

Audit Readiness:
...

Status:
Ready / Not Ready

Rules

1. Use ONLY uploaded document.

2. Never guess.

3. Mention only compliance issues found.

Document

{text}
"""

    return ask_ai(prompt, text)