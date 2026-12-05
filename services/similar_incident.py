from database.db import get_documents

def find_similar_incident(text):

    documents = get_documents()

    text = text.lower()

    for doc in documents:

        file_name = doc[1]

        document_text = doc[2].lower()

        # Bearing Wear

        if "bearing wear" in text and "bearing wear" in document_text:

            return {
                "document": file_name,
                "issue": "Bearing Wear",
                "action": "Bearing Replaced",
                "result": "Issue Resolved",
                "recommendation": "Repeat same maintenance process."
            }

        # Seal Leakage

        if "seal leakage" in text and "seal leakage" in document_text:

            return {
                "document": file_name,
                "issue": "Seal Leakage",
                "action": "Seal Replaced",
                "result": "Pressure Restored",
                "recommendation": "Replace seal immediately."
            }

    return {
        "document":"No Similar Incident",
        "issue":"-",
        "action":"-",
        "result":"-",
        "recommendation":"No previous incident available."
    }