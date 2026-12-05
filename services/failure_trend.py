from services.ai_copilot import ask_ai

def generate_failure_trend(context):

    prompt = f"""
You are a Senior Industrial Reliability Engineer.

Analyze ALL uploaded industrial documents.

Return ONLY in this format.

Failure Trend

Repeated Equipment

Failure Count

Most Common Issue

Trend

Failure Probability

Reason

Recommendation

Rules

1. Use ONLY uploaded documents.
2. Never guess.
3. If no trend exists, write:
"No failure trend found."

Documents

{context}
"""

    return ask_ai(prompt, context)