def get_recommendations(text):

    recommendations=[]

    text=text.lower()

    if "bearing wear" in text:
        recommendations.append(
        "Replace bearing and inspect shaft alignment."
        )

    if "low lubrication" in text:
        recommendations.append(
        "Lubricate equipment immediately."
        )

    if "seal leakage" in text:
        recommendations.append(
        "Repair or replace the damaged seal immediately."
        )

    if "expired" in text:
        recommendations.append(
        "Renew expired compliance certificates."
        )

    if "fire extinguisher" in text:
        recommendations.append(
        "Inspect fire extinguisher pressure and expiry date."
    )

    if "routine inspection" in text:
        recommendations.append(
        "Perform routine inspection every 30 days."
    )

    if "ppe" in text:
        recommendations.append(
        "Ensure all workers wear PPE before entering the plant."
    )

    if "safety" in text:
        recommendations.append(
        "Review plant safety checklist."
    )
        
    if len(recommendations)==0:
        recommendations.append(
        "No critical maintenance action required. Continue regular inspection schedule."
    )

    return recommendations