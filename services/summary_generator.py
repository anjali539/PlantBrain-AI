from click import prompt

from services.ai_copilot import model

def generate_summary(text):

    prompt = f"""
You are an Industrial Plant AI Assistant.

Read the plant document.

Return ONLY plain text.

Never use Markdown.

If recommendations are not written in the document,
generate practical maintenance recommendations yourself.

Format:

Plant Name:
Equipment:
Issues:
Recommendations:
Risk Level:

Document:

{text}
"""

    from google.api_core.exceptions import ResourceExhausted

    try:
        response = model.generate_content(prompt)
        return response.text

    except ResourceExhausted:
        return "⚠ Summary generation skipped because Gemini quota is exceeded."