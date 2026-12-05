from services.ai_copilot import model
def get_compliance_score(text):

    score = 100

    text = text.lower()

    if "expired" in text:
        score -= 30

    if "pending" in text:
        score -= 10

    if "bearing wear" in text:
        score -= 20

    if "seal leakage" in text:
        score -= 15

    return max(score, 0)