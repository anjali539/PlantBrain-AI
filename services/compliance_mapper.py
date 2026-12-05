def map_compliance(issue):

    issue = issue.lower()

    rules = {

        "bearing wear": {
            "standard": "OISD-STD-137",
            "department": "Maintenance"
        },

        "seal leakage": {
            "standard": "ISO 14224",
            "department": "Maintenance"
        },

        "oil leakage": {
            "standard": "ISO 45001",
            "department": "Operations"
        },

        "fire extinguisher expired": {
            "standard": "Factory Act 1948",
            "department": "Safety"
        },

        "ppe not used": {
            "standard": "OSHA",
            "department": "Safety"
        },

        "pressure high": {
            "standard": "PESO",
            "department": "Process"
        }

    }

    return rules.get(issue.lower(), {
        "standard": "General Industrial Guideline",
        "department": "Plant"
    })