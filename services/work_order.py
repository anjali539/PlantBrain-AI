from datetime import datetime

def generate_work_order(equipment, issues):

    work_order = {}

    work_order["id"] = "WO-" + datetime.now().strftime("%Y%m%d%H%M")

    work_order["equipment"] = equipment

    if len(issues) >= 3:
        priority = "High"
        due = "24 Hours"

    elif len(issues) == 2:
        priority = "Medium"
        due = "3 Days"

    else:
        priority = "Low"
        due = "7 Days"

    work_order["priority"] = priority

    work_order["issue"] = ", ".join([i["issue"] for i in issues])

    work_order["assigned"] = "Maintenance Team"

    work_order["due"] = due

    work_order["status"] = "Open"

    return work_order