from services.ai_copilot import model

def get_ai_insight(text):

    prompt=f"""

Give one industrial insight.

Maximum 2 lines.

{text}

"""

    return model.generate_content(prompt).text