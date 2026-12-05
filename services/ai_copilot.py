
import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("GOOGLE_API_KEY")

genai.configure(api_key=API_KEY)

model = genai.GenerativeModel("gemini-2.5-flash")


def ask_ai(question, context):

    prompt = f"""
You are PlantBrain AI.

Answer ONLY using the uploaded documents.

IMPORTANT RULES

1. Never ignore any uploaded document.

2. If multiple documents mention the same equipment,
combine the information.

3. If an answer exists in the uploaded documents,
DO NOT say "Not mentioned".

4. If information is really missing,
say:

Not found in uploaded documents.

Question

{question}

Uploaded Documents

{context}

Return exactly:

Equipment

Issue

Evidence

Root Cause

Recommendation

Supporting Documents

Confidence
"""
    from google.api_core.exceptions import ResourceExhausted

    try:
        response = model.generate_content(prompt)
        return response.text

    except ResourceExhausted:
        return "Gemini quota exceeded. Please try again after 1 minute."
