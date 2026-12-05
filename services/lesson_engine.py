from services.ai_copilot import ask_ai


def generate_lessons(context):
    """
    Generate AI-based lessons learned from all uploaded industrial documents.
    """

    prompt = f"""
You are a Senior Industrial Reliability Engineer.

Analyze ALL uploaded industrial documents together.

Do NOT summarize the documents.

Identify repeated failure patterns and generate Lessons Learned.

Return ONLY in the following format.

Lessons Learned
---------------
Repeated Equipment:
...

Repeated Issues:
...

Failure Pattern:
...

Business Risk:
...

Permanent Solution:
...

Preventive Maintenance Plan:
...

Confidence:
...

Rules:
1. Use ONLY the uploaded documents.
2. Never guess information.
3. If no repeated failures are found, write:
"No repeated failure pattern found."

Documents:
{context}
"""

    return ask_ai(prompt, context)