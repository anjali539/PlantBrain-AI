def predict_failure(text):

    text = text.lower()

    if "bearing wear" in text and "low lubrication" in text:
        return {
            "failure": "Bearing Failure",
            "probability": "92%",
            "days": "7 Days"
        }

    elif "seal leakage" in text:
        return {
            "failure": "Pressure Loss",
            "probability": "85%",
            "days": "10 Days"
        }

    else:
        return {
            "failure": "No Major Failure",
            "probability": "15%",
            "days": "-"
        }