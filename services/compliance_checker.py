def check_compliance(text):

    text = text.lower()

    issues = []

    if any(word in text for word in [
        "bearing wear",
        "bearing failure",
        "bearing damaged",
        "bearing overheating"
    ]):

        issues.append({
            "issue": "Bearing Failure",
            "severity": "High"
        })


    if any(word in text for word in [
        "seal leakage",
        "oil leakage",
        "hydraulic leakage",
        "fluid leakage"
    ]):

        issues.append({
            "issue":"Seal Leakage",
            "severity":"High"
        })


    if any(word in text for word in [
        "low lubrication",
        "insufficient lubrication",
        "lubrication issue",
        "lubrication failure"
    ]):

        issues.append({
            "issue":"Low Lubrication",
            "severity":"Medium"
        })


    if "fire extinguisher expired" in text:

        issues.append({
            "issue":"Factory Act Fire Safety Violation",
            "severity":"High"
        })


    if any(word in text for word in [
        "ppe not worn",
        "ppe missing",
        "no helmet",
        "no gloves",
        "no safety shoes"
    ]):

        issues.append({
            "issue":"PPE Violation",
            "severity":"High"
        })


    if any(word in text for word in [
        "oil spill",
        "chemical spill",
        "acid spill"
    ]):

        issues.append({
            "issue":"Chemical Spill",
            "severity":"High"
        })


    if "routine inspection" in text:

        issues.append({
            "issue":"Routine Inspection Pending",
            "severity":"Low"
        })


    if "safety ppe mandatory" in text:

        issues.append({
            "issue":"PPE Compliance",
            "severity":"Low"
        })


    if "fire extinguisher" in text:

        issues.append({
            "issue":"Fire Safety Inspection",
            "severity":"Medium"
        })

    return issues