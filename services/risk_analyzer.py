from typer import prompt

from services.ai_copilot import model

def analyze_risk(text):

    prompt = f"""
You are an Industrial Plant Risk Analyzer.

Analyze the following plant document.

Return ONLY in this format:

Risk Score: 0-100

Risk Level:
Low / Medium / High

Reason:
- Point 1
- Point 2
- Point 3

Plant Document:

{text}
"""

    from google.api_core.exceptions import ResourceExhausted

    try:
        response = model.generate_content(prompt)
        return response.text

    except ResourceExhausted:
        return "⚠ Gemini quota exceeded. Please wait 1 minute and try again."