import re

def extract_entities(text):

    equipment = []
    standards = []
    chemicals = []

    # Equipment names
    equipment_list = [
        "Pump",
        "Valve",
        "Motor",
        "Compressor",
        "Boiler",
        "Tank",
        "Pipeline",
        "Fire Extinguisher",
        "Generator",
        "Conveyor",
        "Cooling Tower",
        "Heat Exchanger",
        "Turbine",
        "Fan"
    ]

    # Standards
    standard_list = [
        "ISO 9001",
        "ISO 14001",
        "ISO 45001",
        "OSHA",
        "NFPA",
        "PESO",
        "OISD"
    ]

    # Chemicals
    chemical_list = [
        "Hydraulic Oil",
        "Lubricant",
        "Diesel",
        "Grease",
        "Ammonia",
        "Hydrogen",
        "Nitrogen",
        "Acid",
        "Chlorine"
    ]

    # Detect equipment names
    for item in equipment_list:
        if item.lower() in text.lower():
            equipment.append(item)

    # Detect equipment IDs like P-101, V-201, T-501
    ids = re.findall(r"\b[A-Z]{1,3}-\d+\b", text)

    for item in ids:
        if item not in equipment:
            equipment.append(item)

    # Detect standards
    for item in standard_list:
        if item.lower() in text.lower():
            standards.append(item)

    # Detect chemicals
    for item in chemical_list:
        if item.lower() in text.lower():
            chemicals.append(item)

    return {
        "equipment": equipment,
        "standards": standards,
        "chemicals": chemicals
    }