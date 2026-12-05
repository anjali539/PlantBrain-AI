# ==========================================================
# STANDARD LIBRARIES
# ==========================================================

import os
import re
import time
import shutil
import zipfile
import tempfile
from datetime import datetime

# ==========================================================
# FLASK
# ==========================================================

from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    send_from_directory,
    jsonify
)

# ==========================================================
# PDF REPORT
# ==========================================================

from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer
)

from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import letter

# ==========================================================
# DATABASE
# ==========================================================

from database.db import (
    create_database,
    save_document,
    save_entity,
    save_compliance,
    delete_document,
    get_document_count,
    get_equipment_count,
    get_entities,
    get_compliance_count,
    get_compliance,
    get_documents,
    get_failure_history,
    get_all_documents_text,
    get_document_names
)

# ==========================================================
# AI SERVICES
# ==========================================================

from services.pdf_reader import extract_text
from services.entity_extractor import extract_entities
from services.compliance_checker import check_compliance
from services.recommendation_engine import get_recommendations
from services.ai_copilot import ask_ai

from services.chroma_rag import (
    build_index,
    search,
    delete_document_vectors
)

from services.knowledge_graph import build_graph
from services.failure_trend import generate_failure_trend
from services.lesson_engine import generate_lessons
from services.similar_incident import find_similar_incident
from services.compliance_mapper import map_compliance
from services.interactive_graph import generate_graph
from services.work_order import generate_work_order

from services.dashboard_state import dashboard_state

# ==========================================================
# FLASK APP
# ==========================================================

app = Flask(__name__)

app.secret_key = "plantbrain_secret_key"

UPLOAD_FOLDER = "uploads"
REPORT_FOLDER = "reports"

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["REPORT_FOLDER"] = REPORT_FOLDER

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(REPORT_FOLDER, exist_ok=True)

# ==========================================================
# CREATE DATABASE
# ==========================================================

create_database()

# ==========================================================
# GLOBAL VARIABLES
# ==========================================================

last_summary = ""

last_prediction = ""

last_health = "100% Healthy"

last_risk = ""

last_risk_meter = 0

last_schedule = {}

last_rca = {}

last_insight = ""

last_recommendations = []

last_compliance_score = 100

last_compliance_ai = "Audit Pending"

last_lessons = []

last_trend = {}

last_incident = {}

last_compliance_mapping = []

last_work_order = {}

last_failure_count = {}

last_ai_confidence = 0

last_demo = False

trend_equipment = ""

common_issue = ""

response_time = 0

roi_data = {
    "documents": 0,
    "time_saved": 0,
    "downtime_saved": 0,
    "money_saved": 0,
    "roi": 0
}

# ==========================================================
# DASHBOARD DEFAULT STATE
# ==========================================================

dashboard_state.update({

    "summary": last_summary,

    "prediction": last_prediction,

    "health": last_health,

    "risk": last_risk,

    "risk_meter": last_risk_meter,

    "schedule": last_schedule,

    "rca": last_rca,

    "insight": last_insight,

    "recommendations": last_recommendations,

    "compliance_score": last_compliance_score,

    "compliance_ai": last_compliance_ai,

    "lessons": last_lessons,

    "trend": last_trend,

    "incident": last_incident,

    "compliance_mapping": last_compliance_mapping,

    "work_order": last_work_order,

    "failure_count": last_failure_count,

    "ai_confidence": last_ai_confidence,

    "trend_equipment": trend_equipment,

    "common_issue": common_issue,

    "response_time": response_time,

    "roi": roi_data,

    "demo": last_demo

})
# ==========================================================
# DASHBOARD (FINAL)
# ==========================================================

@app.route("/")
def dashboard():

    try:

        # ======================================================
        # DATABASE DATA
        # ======================================================

        total_documents = get_document_count()
        equipment_count = get_equipment_count()
        compliance_count = get_compliance_count()

        documents = get_documents()
        entities = get_entities()
        compliance = get_compliance()
        history = get_failure_history()

        # Latest uploads first
        documents = sorted(
            documents,
            key=lambda x: x[0],
            reverse=True
        )

        # ======================================================
        # COMPLIANCE SEVERITY CHART
        # ======================================================

        severity = {
            "High": 0,
            "Medium": 0,
            "Low": 0
        }

        for issue in compliance:

            level = issue[1]

            if level in severity:
                severity[level] += 1

        # ======================================================
        # EQUIPMENT CHART
        # ======================================================

        equipment_dict = {}

        for entity in entities:

            if entity[0] == "Equipment":

                equipment_dict[entity[1]] = (
                    equipment_dict.get(entity[1], 0) + 1
                )

        equipment_names = list(equipment_dict.keys())
        equipment_values = list(equipment_dict.values())
        # ======================================================
        # FAILURE TREND CHART
        # ======================================================

        trend_labels = []
        trend_values = []

        for equipment, count in history:

            trend_labels.append(equipment)
            trend_values.append(count)

        # ======================================================
        # FAILURE HISTORY TABLE
        # ======================================================

        failure_table = []

        for equipment, count in history:

            if count >= 5:

                risk = "🔴 High"

                recommendation = "Immediate Maintenance"

            elif count >= 3:

                risk = "🟠 Medium"

                recommendation = "Preventive Maintenance"

            else:

                risk = "🟢 Low"

                recommendation = "Routine Inspection"

            failure_table.append({

                "equipment": equipment,

                "count": count,

                "risk": risk,

                "recommendation": recommendation

            })

        # ======================================================
        # ROI DEFAULT
        # ======================================================

        roi = dashboard_state.get("roi")

        if not roi:

            roi = {

                "documents": 0,

                "time_saved": 0,

                "downtime_saved": 0,

                "money_saved": 0,

                "roi": 0

            }

        # ======================================================
        # DASHBOARD
        # ======================================================

        return render_template(

            "dashboard.html",

            # -------------------------
            # Dashboard Cards
            # -------------------------

            total_documents=total_documents,
            equipment_count=equipment_count,
            compliance_count=compliance_count,

            # -------------------------
            # Database
            # -------------------------

            documents=documents,
            entities=entities,
            compliance=compliance,

            # -------------------------
            # Charts
            # -------------------------

            equipment_names=equipment_names,
            equipment_values=equipment_values,

            trend_labels=trend_labels,
            trend_values=trend_values,

            severity_labels=list(severity.keys()),
            severity_values=list(severity.values()),

            # -------------------------
            # AI Dashboard
            # -------------------------

            insight=dashboard_state.get("insight", ""),

            recommendations=dashboard_state.get(
                "recommendations", []
            ),

            summary=dashboard_state.get(
                "summary", ""
            ),

            prediction=dashboard_state.get(
                "prediction", ""
            ),

            health=dashboard_state.get(
                "health", "100% Healthy"
            ),

            risk=dashboard_state.get(
                "risk", ""
            ),

            risk_meter=dashboard_state.get(
                "risk_meter", 0
            ),

            compliance_score=dashboard_state.get(
                "compliance_score", 100
            ),

            compliance_ai=dashboard_state.get(
                "compliance_ai", ""
            ),

            lessons=dashboard_state.get(
                "lessons", []
            ),

            trend=dashboard_state.get(
                "trend", {}
            ),

            incident=dashboard_state.get(
                "incident", {}
            ),

            compliance_mapping=dashboard_state.get(
                "compliance_mapping", []
            ),

            roi_data=roi,

            work_order=dashboard_state.get(
                "work_order", {}
            ),

            schedule=dashboard_state.get(
                "schedule", {}
            ),

            rca=dashboard_state.get(
                "rca", {}
            ),

            failure_count=dashboard_state.get(
                "failure_count", {}
            ),

            ai_confidence=dashboard_state.get(
                "ai_confidence", 0
            ),

            trend_equipment=dashboard_state.get(
                "trend_equipment", ""
            ),

            common_issue=dashboard_state.get(
                "common_issue", ""
            ),

            response_time=dashboard_state.get(
                "response_time", 0
            ),

            last_demo=dashboard_state.get(
                "demo", False
            ),

            maintenance_equipment=dashboard_state.get(
                "schedule", {}
            ).get("equipment", ""),

            maintenance_priority=dashboard_state.get(
                "schedule", {}
            ).get("priority", ""),

            failure_table=failure_table

        )

    except Exception as e:

        print(f"\nDashboard Error : {e}\n")

        flash(
            "Unable to load dashboard.",
            "danger"
        )

        return render_template(
            "dashboard.html",
            total_documents=0,
            equipment_count=0,
            compliance_count=0,
            documents=[],
            entities=[],
            compliance=[],
            equipment_names=[],
            equipment_values=[],
            trend_labels=[],
            trend_values=[],
            severity_labels=[],
            severity_values=[],
            today_insight="",
            recommendations=[],
            last_summary="",
            prediction="",
            health="N/A",
            risk="",
            risk_meter=0,
            compliance_score=0,
            compliance_ai="",
            lessons=[],
            trend={},
            incident={},
            compliance_mapping=[],
            roi_data={},
            work_order={},
            schedule={},
            rca={},
            failure_count={},
            ai_confidence=0,
            trend_equipment="",
            common_issue="",
            response_time=0,
            last_demo=False,
            maintenance_equipment="",
            maintenance_priority="",
            failure_table=[]
        )
# ==========================================================
# UPLOAD PAGE (FINAL)
# ==========================================================

@app.route("/upload-page")
def upload_page():

    try:

        # Dashboard Statistics
        stats = {

            "documents": get_document_count(),

            "equipment": get_equipment_count(),

            "compliance": get_compliance_count()

        }

        return render_template(

            "upload.html",

            stats=stats,

            title="Upload Industrial Document"

        )

    except Exception as e:

        print(f"\nUpload Page Error : {e}\n")

        flash(

            "Unable to load upload page.",

            "danger"

        )

        return redirect(
            url_for("dashboard")
        )
# ==========================================================
# UPLOAD PDF (FINAL)
# ==========================================================

@app.route("/upload", methods=["POST"])
def upload_file():

    global last_summary
    global last_prediction
    global last_health
    global last_risk
    global last_risk_meter
    global last_schedule
    global last_rca
    global last_insight
    global last_recommendations
    global last_compliance_score
    global last_compliance_ai
    global last_lessons
    global last_trend
    global last_incident
    global last_compliance_mapping
    global last_work_order
    global last_failure_count
    global last_ai_confidence
    global last_demo

    start = time.time()

    try:

        # ==================================================
        # FILE VALIDATION
        # ==================================================

        if "document" not in request.files:

            flash(
                "Please select a PDF file.",
                "danger"
            )

            return redirect(
                url_for("upload_page")
            )

        file = request.files["document"]

        if file.filename.strip() == "":

            flash(
                "Please select a PDF file.",
                "warning"
            )

            return redirect(
                url_for("upload_page")
            )

        if not file.filename.lower().endswith(".pdf"):

            flash(
                "Only PDF files are allowed.",
                "danger"
            )

            return redirect(
                url_for("upload_page")
            )

        # ==================================================
        # DUPLICATE CHECK
        # ==================================================

        documents = get_documents()

        existing_files = [

            row[1].lower()

            for row in documents

        ]

        if file.filename.lower() in existing_files:

            flash(
                "This document has already been uploaded.",
                "warning"
            )

            return redirect(
                url_for("dashboard")
            )

        # ==================================================
        # SAVE FILE
        # ==================================================

        filepath = os.path.join(

            app.config["UPLOAD_FOLDER"],

            file.filename

        )

        file.save(filepath)

        print("=" * 60)
        print("PDF SAVED SUCCESSFULLY")
        print(filepath)
        print("=" * 60)

        # ==================================================
        # EXTRACT TEXT
        # ==================================================

        text = extract_text(filepath)

        if not text.strip():

            flash(
                "Unable to extract text from PDF.",
                "danger"
            )

            os.remove(filepath)

            return redirect(
                url_for("upload_page")
            )

        text_lower = text.lower()

        print("=" * 60)
        print("TEXT EXTRACTION SUCCESS")
        print("=" * 60)
        print(text[:1000])

        # ==================================================
        # BUILD VECTOR DATABASE
        # ==================================================

        build_index(

            text,

            file.filename

        )

        context, source = search(

            "Repeated failures in all equipment"

        )

        print("=" * 60)
        print("VECTOR DATABASE UPDATED")
        print("=" * 60)

        # ==================================================
        # ENTITY EXTRACTION
        # ==================================================

        entities = extract_entities(text)

        if not entities["equipment"]:

            entities["equipment"].append(
                "Unknown Equipment"
            )

        if not entities["standards"]:

            entities["standards"].append(
                "No Standard Found"
            )

        if not entities["chemicals"]:

            entities["chemicals"].append(
                "No Chemical Found"
            )

        print("=" * 60)
        print("ENTITY EXTRACTION COMPLETE")
        print("=" * 60)

        print(entities)
                # ==================================================
        # SAVE DOCUMENT
        # ==================================================

        document_id = save_document(
            file.filename,
            text
        )

        # ==================================================
        # SAVE ENTITIES
        # ==================================================

        for equipment in entities["equipment"]:
            save_entity(
                document_id,
                "Equipment",
                equipment
            )

        for standard in entities["standards"]:
            save_entity(
                document_id,
                "Standard",
                standard
            )

        for chemical in entities["chemicals"]:
            save_entity(
                document_id,
                "Chemical",
                chemical
            )

        print("=" * 60)
        print("DATABASE UPDATED")
        print("=" * 60)

        # ==================================================
        # COMPLIANCE CHECK
        # ==================================================

        issues = check_compliance(text)

        for issue in issues:

            save_compliance(
                document_id,
                issue["issue"],
                issue["severity"]
            )

        # ==================================================
        # COMPLIANCE SCORE
        # ==================================================

        compliance_score = max(
            0,
            100 - (len(issues) * 10)
        )

        last_compliance_score = compliance_score

        dashboard_state["compliance_score"] = compliance_score

        # ==================================================
        # AI RECOMMENDATIONS
        # ==================================================

        recommendations = get_recommendations(text)

        last_recommendations = recommendations

        dashboard_state["recommendations"] = recommendations

        # ==================================================
        # AI WORK ORDER
        # ==================================================

        equipment = entities["equipment"][0]

        work_order = generate_work_order(
            equipment,
            issues
        )

        last_work_order = work_order

        dashboard_state["work_order"] = work_order

        # ==================================================
        # COMPLIANCE MAPPING
        # ==================================================

        mapping = []

        for issue in issues:

            compliance_info = map_compliance(
                issue["issue"]
            )

            mapping.append({

                "issue": issue["issue"],

                "severity": issue["severity"],

                "standard": compliance_info["standard"],

                "department": compliance_info["department"]

            })

        last_compliance_mapping = mapping

        dashboard_state["compliance_mapping"] = mapping

        # ==================================================
        # FAILURE TREND
        # ==================================================

        trend = generate_failure_trend(text)

        last_trend = trend

        dashboard_state["trend"] = trend

        # ==================================================
        # LESSONS LEARNED
        # ==================================================

        lessons = generate_lessons(text)

        last_lessons = lessons

        dashboard_state["lessons"] = lessons

        # ==================================================
        # SIMILAR INCIDENT
        # ==================================================

        incident = find_similar_incident(text)

        last_incident = incident

        dashboard_state["incident"] = incident

        # ==================================================
        # KNOWLEDGE GRAPH
        # ==================================================

        all_entities = get_entities()

        all_compliance = get_compliance()

        build_graph(
            all_entities,
            all_compliance
        )

        generate_graph(
            all_entities,
            all_compliance
        )

        print("=" * 60)
        print("AI ANALYSIS COMPLETED")
        print("=" * 60)
                # ==================================================
        # PLANT HEALTH SCORE
        # ==================================================

        health = 100

        # Compliance penalties
        health -= len(issues) * 5

        # Historical failures
        history = get_failure_history()

        last_failure_count = {}

        for equipment_name, count in history:
            last_failure_count[equipment_name] = count
            health -= count * 2

        # Keyword penalties

        keyword_penalties = {

            "bearing wear": 10,

            "seal leakage": 8,

            "low lubrication": 5,

            "fire extinguisher": 5,

            "expired": 10,

            "overheating": 8,

            "oil leakage": 6,

            "corrosion": 5,

            "crack": 8,

            "vibration": 6

        }

        for keyword, penalty in keyword_penalties.items():

            if keyword in text_lower:
                health -= penalty

        health = max(0, min(100, health))

        last_health = f"{health}% Healthy"

        dashboard_state["health"] = last_health

        # ==================================================
        # MAINTENANCE SCHEDULE
        # ==================================================

        equipment = entities["equipment"][0]

        if health >= 90:

            schedule = {

                "equipment": equipment,

                "status": "Healthy",

                "date": "30 Days",

                "priority": "Low"

            }

        elif health >= 75:

            schedule = {

                "equipment": equipment,

                "status": "Needs Monitoring",

                "date": "15 Days",

                "priority": "Medium"

            }

        else:

            schedule = {

                "equipment": equipment,

                "status": "Critical",

                "date": "Immediately",

                "priority": "High"

            }

        last_schedule = schedule

        dashboard_state["schedule"] = schedule

        # ==================================================
        # AI RISK METER
        # ==================================================

        risk = 0

        risk += len(issues) * 15

        risk += sum(last_failure_count.values()) * 5

        keyword_risk = {

            "bearing wear": 20,

            "seal leakage": 15,

            "low lubrication": 10,

            "fire extinguisher": 10,

            "oil leakage": 15,

            "overheating": 20,

            "corrosion": 10,

            "crack": 15,

            "vibration": 10

        }

        for keyword, score in keyword_risk.items():

            if keyword in text_lower:
                risk += score

        risk = min(risk, 100)

        last_risk_meter = risk

        dashboard_state["risk_meter"] = risk

        # ==================================================
        # AI PREDICTION
        # ==================================================

        predictions = []

        for equipment_name, count in history:

            if count >= 5:

                predictions.append(
                    f"🔴 {equipment_name}: High Failure Risk"
                )

            elif count >= 3:

                predictions.append(
                    f"🟠 {equipment_name}: Preventive Maintenance Required"
                )

            else:

                predictions.append(
                    f"🟢 {equipment_name}: Operating Normally"
                )

        if not predictions:

            predictions.append(
                "🟢 No historical failures detected."
            )

        last_prediction = "<br>".join(predictions)

        dashboard_state["prediction"] = last_prediction

        # ==================================================
        # AI RISK MESSAGE
        # ==================================================

        if risk >= 80:

            last_risk = """
🔴 HIGH RISK

Immediate maintenance required.

Failure probability is extremely high.
"""

        elif risk >= 50:

            last_risk = """
🟠 MEDIUM RISK

Preventive maintenance recommended.

Monitor equipment closely.
"""

        else:

            last_risk = """
🟢 LOW RISK

Equipment operating normally.

Continue routine inspection.
"""

        dashboard_state["risk"] = last_risk

        print("=" * 60)
        print("PLANT HEALTH ANALYSIS COMPLETED")
        print("=" * 60)
                # ==================================================
        # AI DAILY INSIGHT
        # ==================================================

        issue_names = [issue["issue"] for issue in issues]

        if not issue_names:

            last_insight = f"""
🟢 AI ALERT

{equipment} is operating normally.

No compliance issues detected.

Continue routine inspection.
"""

        elif len(issue_names) <= 2:

            last_insight = f"""
🟠 AI ALERT

Minor issues detected in {equipment}

Issues:
{", ".join(issue_names)}

Recommendation:
Perform preventive maintenance.
"""

        else:

            last_insight = f"""
🔴 AI ALERT

Critical issues detected in {equipment}

Issues:
{", ".join(issue_names)}

Immediate maintenance required.
"""

        dashboard_state["insight"] = last_insight

        # ==================================================
        # ROOT CAUSE ANALYSIS (RCA)
        # ==================================================

        if not issue_names:

            last_rca = {

                "equipment": equipment,

                "root_cause": "No Failure",

                "failure": "None",

                "impact": "Plant Operating Normally",

                "recommendation": "Continue Routine Inspection"

            }

        elif len(issue_names) >= 3:

            last_rca = {

                "equipment": equipment,

                "root_cause": issue_names[0],

                "failure": ", ".join(issue_names),

                "impact": "High Production Risk",

                "recommendation": "Immediate Maintenance"

            }

        elif len(issue_names) == 2:

            last_rca = {

                "equipment": equipment,

                "root_cause": issue_names[0],

                "failure": ", ".join(issue_names),

                "impact": "Medium Operational Risk",

                "recommendation": "Schedule Preventive Maintenance"

            }

        else:

            last_rca = {

                "equipment": equipment,

                "root_cause": issue_names[0],

                "failure": issue_names[0],

                "impact": "Low Operational Risk",

                "recommendation": "Monitor Equipment"

            }

        dashboard_state["rca"] = last_rca

        # ==================================================
        # ROI CALCULATION
        # ==================================================

        documents = get_document_count()

        roi_data = {

            "documents": documents,

            "time_saved": documents * 35,

            "downtime_saved": documents * 2,

            "money_saved": documents * 50000,

            "roi": min(
                300,
                documents * 25
            )

        }

        dashboard_state["roi"] = roi_data

        # ==================================================
        # AI CONFIDENCE SCORE
        # ==================================================

        confidence = 60

        confidence += min(documents * 5, 20)

        confidence += min(len(all_entities), 10)

        confidence += min(len(text) // 1000, 10)

        confidence -= len(issues) * 2

        confidence = max(70, min(99, confidence))

        last_ai_confidence = confidence

        dashboard_state["ai_confidence"] = confidence

        # ==================================================
        # EXECUTIVE SUMMARY
        # ==================================================

        equipment_list = ", ".join(
            entities["equipment"]
        )

        dashboard_state["summary"] = f"""
<h4>PlantBrain AI Executive Summary</h4>

<ul>

<li><b>Documents Analysed :</b> {documents}</li>

<li><b>Equipment :</b> {equipment_list}</li>

<li><b>Compliance Score :</b> {compliance_score}%</li>

<li><b>Plant Health :</b> {last_health}</li>

<li><b>Risk Meter :</b> {last_risk_meter}%</li>

<li><b>AI Confidence :</b> {confidence}%</li>

<li><b>Estimated Downtime Saved :</b>
{roi_data['downtime_saved']} Hours</li>

<li><b>Estimated Financial Saving :</b>
₹{roi_data['money_saved']}</li>

</ul>

<hr>

<h4>AI Recommendation</h4>

<ul>

<li>Review all detected compliance issues.</li>

<li>Perform preventive maintenance.</li>

<li>Generate compliance report before audit.</li>

<li>Use AI Copilot for detailed investigation.</li>

</ul>
"""

        # ==================================================
        # COMPLIANCE AI MESSAGE
        # ==================================================

        dashboard_state["compliance_ai"] = (
            "Audit pending. "
            "Open AI Copilot to generate a detailed compliance report."
        )

        # ==================================================
        # DEMO FLAG
        # ==================================================

        dashboard_state["demo"] = True

        # ==================================================
        # RESPONSE TIME
        # ==================================================

        dashboard_state["response_time"] = round(
            time.time() - start,
            2
        )

        print("=" * 60)
        print("UPLOAD COMPLETED SUCCESSFULLY")
        print("=" * 60)

        flash(
            "Document uploaded and analyzed successfully!",
            "success"
        )

        return redirect(
            url_for("dashboard")
        )

    except Exception as e:

        print(e)

        flash(
            f"Upload Failed : {str(e)}",
            "danger"
        )

        return redirect(
            url_for("upload_page")
        )  
# ==========================================================
# AUDIT PACKAGE (FINAL)
# PART 1
# ==========================================================

@app.route("/audit-package")
def audit_package():

    temp_dir = tempfile.mkdtemp()

    try:

        # =====================================================
        # FILE PATHS
        # =====================================================

        summary_path = os.path.join(
            temp_dir,
            "AI_Executive_Summary.txt"
        )

        compliance_path = os.path.join(
            temp_dir,
            "Compliance_Report.txt"
        )

        rca_path = os.path.join(
            temp_dir,
            "Root_Cause_Analysis.txt"
        )

        workorder_path = os.path.join(
            temp_dir,
            "AI_Work_Order.txt"
        )

        lessons_path = os.path.join(
            temp_dir,
            "Lessons_Learned.txt"
        )

        recommendation_path = os.path.join(
            temp_dir,
            "Recommendations.txt"
        )

        pdf_report_path = os.path.join(
            temp_dir,
            "PlantBrain_AI_Report.pdf"
        )

        # =====================================================
        # EXECUTIVE SUMMARY
        # =====================================================

        with open(
            summary_path,
            "w",
            encoding="utf-8"
        ) as f:

            f.write("=" * 70 + "\n")
            f.write("PLANTBRAIN AI EXECUTIVE SUMMARY\n")
            f.write("=" * 70 + "\n\n")

            f.write(
                f"Compliance Score : {dashboard_state.get('compliance_score',0)}%\n"
            )

            f.write(
                f"Plant Health     : {dashboard_state.get('health','N/A')}\n"
            )

            f.write(
                f"Risk Meter       : {dashboard_state.get('risk_meter',0)}%\n"
            )

            f.write(
                f"AI Confidence    : {dashboard_state.get('ai_confidence',0)}%\n\n"
            )

            summary = dashboard_state.get(
                "summary",
                "No Summary Available"
            )

            summary = (
                summary.replace("<br>", "\n")
                .replace("<br/>", "\n")
                .replace("<ul>", "")
                .replace("</ul>", "")
                .replace("<li>", "- ")
                .replace("</li>", "\n")
                .replace("<h4>", "")
                .replace("</h4>", "\n")
                .replace("<b>", "")
                .replace("</b>", "")
                .replace("<hr>", "\n")
            )

            f.write(summary)

            f.write("\n\n")

            f.write("=" * 70 + "\n")
            f.write("Generated by PlantBrain AI\n")

        # =====================================================
        # COMPLIANCE REPORT
        # =====================================================

        with open(
            compliance_path,
            "w",
            encoding="utf-8"
        ) as f:

            f.write("=" * 70 + "\n")
            f.write("COMPLIANCE REPORT\n")
            f.write("=" * 70 + "\n\n")

            compliance = get_compliance()

            if compliance:

                for issue, severity in compliance:

                    f.write(
                        f"{issue} | Severity : {severity}\n"
                    )

            else:

                f.write(
                    "No compliance issues detected.\n"
                )

        # =====================================================
        # ROOT CAUSE ANALYSIS
        # =====================================================

        with open(
            rca_path,
            "w",
            encoding="utf-8"
        ) as f:

            f.write("=" * 70 + "\n")
            f.write("ROOT CAUSE ANALYSIS\n")
            f.write("=" * 70 + "\n\n")

            rca = dashboard_state.get(
                "rca",
                {}
            )

            if rca:

                for key, value in rca.items():

                    f.write(
                        f"{key.title()} : {value}\n"
                    )

            else:

                f.write(
                    "No RCA Available."
                )
                # =====================================================
        # AI WORK ORDER
        # =====================================================

        with open(
            workorder_path,
            "w",
            encoding="utf-8"
        ) as f:

            f.write("=" * 70 + "\n")
            f.write("AI GENERATED WORK ORDER\n")
            f.write("=" * 70 + "\n\n")

            work_order = dashboard_state.get(
                "work_order",
                {}
            )

            if work_order:

                for key, value in work_order.items():

                    f.write(
                        f"{key.title()} : {value}\n"
                    )

            else:

                f.write(
                    "No Work Order Generated.\n"
                )

        # =====================================================
        # LESSONS LEARNED
        # =====================================================

        with open(
            lessons_path,
            "w",
            encoding="utf-8"
        ) as f:

            f.write("=" * 70 + "\n")
            f.write("LESSONS LEARNED\n")
            f.write("=" * 70 + "\n\n")

            lessons = dashboard_state.get(
                "lessons",
                []
            )

            if lessons:

                if isinstance(lessons, list):

                    for lesson in lessons:

                        f.write(f"• {lesson}\n")

                else:

                    f.write(str(lessons))

            else:

                f.write(
                    "No Lessons Available.\n"
                )

        # =====================================================
        # AI RECOMMENDATIONS
        # =====================================================

        with open(
            recommendation_path,
            "w",
            encoding="utf-8"
        ) as f:

            f.write("=" * 70 + "\n")
            f.write("AI RECOMMENDATIONS\n")
            f.write("=" * 70 + "\n\n")

            recommendations = dashboard_state.get(
                "recommendations",
                []
            )

            if recommendations:

                for item in recommendations:

                    f.write(f"• {item}\n")

            else:

                f.write(
                    "No Recommendations Available.\n"
                )

        # =====================================================
        # CREATE PDF REPORT
        # =====================================================

        styles = getSampleStyleSheet()

        doc = SimpleDocTemplate(
            pdf_report_path,
            pagesize=letter
        )

        story = []

        story.append(
            Paragraph(
                "PlantBrain AI Industrial Audit Report",
                styles["Title"]
            )
        )

        story.append(
            Spacer(1, 20)
        )

        story.append(
            Paragraph(
                "<b>Compliance Score</b>",
                styles["Heading2"]
            )
        )

        story.append(
            Paragraph(
                f"{dashboard_state.get('compliance_score',0)}%",
                styles["BodyText"]
            )
        )

        story.append(
            Spacer(1, 15)
        )

        story.append(
            Paragraph(
                "<b>Plant Health</b>",
                styles["Heading2"]
            )
        )

        story.append(
            Paragraph(
                dashboard_state.get(
                    "health",
                    "N/A"
                ),
                styles["BodyText"]
            )
        )

        story.append(
            Spacer(1, 15)
        )

        story.append(
            Paragraph(
                "<b>Risk Meter</b>",
                styles["Heading2"]
            )
        )

        story.append(
            Paragraph(
                f"{dashboard_state.get('risk_meter',0)}%",
                styles["BodyText"]
            )
        )

        story.append(
            Spacer(1, 15)
        )

        story.append(
            Paragraph(
                "<b>AI Confidence</b>",
                styles["Heading2"]
            )
        )

        story.append(
            Paragraph(
                f"{dashboard_state.get('ai_confidence',0)}%",
                styles["BodyText"]
            )
        )

        story.append(
            Spacer(1, 20)
        )
                # =====================================================
        # EXECUTIVE SUMMARY
        # =====================================================

        story.append(
            Paragraph(
                "<b>AI Executive Summary</b>",
                styles["Heading2"]
            )
        )

        summary = dashboard_state.get(
            "summary",
            "No Summary Available"
        )

        story.append(
            Paragraph(
                summary.replace("\n", "<br/>"),
                styles["BodyText"]
            )
        )

        story.append(
            Spacer(1, 20)
        )

        # =====================================================
        # TODAY'S AI INSIGHT
        # =====================================================

        story.append(
            Paragraph(
                "<b>Today's AI Insight</b>",
                styles["Heading2"]
            )
        )

        insight = dashboard_state.get(
            "insight",
            "No Insight Available"
        )

        story.append(
            Paragraph(
                insight.replace("\n", "<br/>"),
                styles["BodyText"]
            )
        )

        story.append(
            Spacer(1, 20)
        )

        # =====================================================
        # AI PREDICTION
        # =====================================================

        story.append(
            Paragraph(
                "<b>Predictive Maintenance</b>",
                styles["Heading2"]
            )
        )

        prediction = dashboard_state.get(
            "prediction",
            "No Prediction Available"
        )

        story.append(
            Paragraph(
                prediction.replace("<br>", "<br/>"),
                styles["BodyText"]
            )
        )

        story.append(
            Spacer(1, 20)
        )

        # =====================================================
        # COMPLIANCE MAPPING
        # =====================================================

        story.append(
            Paragraph(
                "<b>Compliance Mapping</b>",
                styles["Heading2"]
            )
        )

        mapping = dashboard_state.get(
            "compliance_mapping",
            []
        )

        if mapping:

            for item in mapping:

                story.append(
                    Paragraph(
                        f"""
                        <b>Issue :</b> {item['issue']}<br/>
                        <b>Standard :</b> {item['standard']}<br/>
                        <b>Department :</b> {item['department']}<br/>
                        <b>Severity :</b> {item['severity']}
                        """,
                        styles["BodyText"]
                    )
                )

                story.append(
                    Spacer(1, 10)
                )

        else:

            story.append(
                Paragraph(
                    "No Compliance Mapping Available.",
                    styles["BodyText"]
                )
            )

        story.append(
            Spacer(1, 20)
        )

        # =====================================================
        # ROI SUMMARY
        # =====================================================

        story.append(
            Paragraph(
                "<b>Business ROI</b>",
                styles["Heading2"]
            )
        )

        roi = dashboard_state.get(
            "roi",
            {}
        )

        story.append(
            Paragraph(
                f"Documents Analysed : {roi.get('documents',0)}",
                styles["BodyText"]
            )
        )

        story.append(
            Paragraph(
                f"Time Saved : {roi.get('time_saved',0)} Minutes",
                styles["BodyText"]
            )
        )

        story.append(
            Paragraph(
                f"Downtime Saved : {roi.get('downtime_saved',0)} Hours",
                styles["BodyText"]
            )
        )

        story.append(
            Paragraph(
                f"Estimated Saving : ₹{roi.get('money_saved',0)}",
                styles["BodyText"]
            )
        )

        story.append(
            Paragraph(
                f"ROI : {roi.get('roi',0)}%",
                styles["BodyText"]
            )
        )

        story.append(
            Spacer(1, 25)
        )

        # =====================================================
        # FOOTER
        # =====================================================

        story.append(
            Paragraph(
                "<b>Generated by PlantBrain AI Industrial Intelligence Platform</b>",
                styles["Heading3"]
            )
        )

        story.append(
            Paragraph(
                "This report is automatically generated using AI-powered document intelligence, predictive maintenance, compliance analysis, knowledge graph, recommendation engine and industrial analytics.",
                styles["BodyText"]
            )
        )

        # =====================================================
        # BUILD PDF
        # =====================================================

        doc.build(story)
                # =====================================================
        # COPY ALL UPLOADED PDF FILES
        # =====================================================

        upload_folder = app.config["UPLOAD_FOLDER"]

        uploaded_docs = os.path.join(
            temp_dir,
            "Uploaded_Documents"
        )

        if os.path.exists(upload_folder):

            os.makedirs(
                uploaded_docs,
                exist_ok=True
            )

            for filename in os.listdir(upload_folder):

                source = os.path.join(
                    upload_folder,
                    filename
                )

                destination = os.path.join(
                    uploaded_docs,
                    filename
                )

                if os.path.isfile(source):

                    shutil.copy2(
                        source,
                        destination
                    )

        # =====================================================
        # CREATE AUDIT ZIP PACKAGE
        # =====================================================

        zip_path = os.path.join(
            temp_dir,
            "PlantBrain_Audit_Evidence.zip"
        )

        with zipfile.ZipFile(
            zip_path,
            "w",
            zipfile.ZIP_DEFLATED
        ) as zipf:

            for root, dirs, files in os.walk(temp_dir):

                for file in files:

                    if file.endswith(".zip"):
                        continue

                    full_path = os.path.join(
                        root,
                        file
                    )

                    arc_name = os.path.relpath(
                        full_path,
                        temp_dir
                    )

                    zipf.write(
                        full_path,
                        arc_name
                    )

        print("=" * 70)
        print("AUDIT PACKAGE CREATED SUCCESSFULLY")
        print("=" * 70)

        # =====================================================
        # DOWNLOAD ZIP
        # =====================================================

        return send_from_directory(
            temp_dir,
            "PlantBrain_Audit_Evidence.zip",
            as_attachment=True
        )

    # =====================================================
    # ERROR HANDLING
    # =====================================================

    except Exception as e:

        print("=" * 70)
        print("AUDIT PACKAGE ERROR")
        print(str(e))
        print("=" * 70)

        flash(
            f"Audit Package Error : {str(e)}",
            "danger"
        )

        return redirect(
            url_for("dashboard")
        )
# ==========================================================
# AI COPILOT PAGE
# ==========================================================

@app.route("/ai-copilot")
def ai_copilot():

    return render_template(
        "ai_copilot.html"
    )


# ==========================================================
# AI COPILOT API
# ==========================================================

@app.route("/ask-ai", methods=["POST"])
def ask_ai_route():
    try:

        question = request.form.get(
            "question",
            ""
        ).strip()

        if not question:

            return {

                "success": False,

                "answer": "Please enter a question."

            }
                # =====================================================
        # START TIMER
        # =====================================================

        start_time = time.time()

        # =====================================================
        # RAG SEARCH
        # =====================================================

        context, source = search(question)

        if not context:

            return {

                "success": False,

                "answer": (
                    "No relevant information found in the uploaded "
                    "documents. Please upload industrial documents first."
                )

            }

        # =====================================================
        # AI RESPONSE
        # =====================================================

        answer = ask_ai(
            question,
            context
        )

        if not answer:

            answer = (
                "AI could not generate an answer."
            )

        # =====================================================
        # AI CONFIDENCE
        # =====================================================

        confidence = 75

        confidence += min(
            len(context) // 500,
            15
        )

        confidence += min(
            len(question) // 20,
            5
        )

        confidence = min(
            confidence,
            98
        )

        # =====================================================
        # RESPONSE TIME
        # =====================================================

        response_time = round(
            time.time() - start_time,
            2
        )

        # =====================================================
        # SUGGESTED QUESTIONS
        # =====================================================

        suggestions = [

            "What are the major compliance issues?",

            "Predict future equipment failures.",

            "Generate maintenance recommendations.",

            "Explain the root cause of failure.",

            "Which equipment is at highest risk?"

        ]

                # =====================================================
        # SAVE AI COPILOT STATS
        # =====================================================

        dashboard_state["response_time"] = response_time
        dashboard_state["ai_confidence"] = confidence

        # =====================================================
        # OPTIONAL CHAT HISTORY
        # =====================================================

        if "chat_history" not in dashboard_state:
            dashboard_state["chat_history"] = []

        dashboard_state["chat_history"].append({

            "question": question,

            "answer": answer,

            "source": source,

            "confidence": confidence,

            "time": response_time

        })

        # Keep only latest 10 chats

        dashboard_state["chat_history"] = (
            dashboard_state["chat_history"][-10:]
        )

        # =====================================================
        # RETURN JSON RESPONSE
        # =====================================================

        return {

            "success": True,

            "answer": answer,

            "source": source,

            "confidence": confidence,

            "response_time": response_time,

            "suggestions": suggestions

        }

    # =====================================================
    # ERROR HANDLING
    # =====================================================

    except Exception as e:

        print("=" * 60)
        print("AI COPILOT ERROR")
        print(str(e))
        print("=" * 60)

        return {

            "success": False,

            "answer": f"AI Copilot Error : {str(e)}"

        }
# ==========================================================
# GENERATE PROFESSIONAL AI REPORT
# FINAL VERSION - PART 1
# ==========================================================

@app.route("/generate-report")
def generate_report():

    try:

        # =====================================================
        # REPORT DIRECTORY
        # =====================================================

        report_folder = "reports"

        os.makedirs(
            report_folder,
            exist_ok=True
        )

        report_path = os.path.join(
            report_folder,
            "PlantBrain_AI_Report.pdf"
        )

        # =====================================================
        # PDF DOCUMENT
        # =====================================================

        doc = SimpleDocTemplate(

            report_path,

            pagesize=letter,

            rightMargin=40,

            leftMargin=40,

            topMargin=40,

            bottomMargin=40

        )

        styles = getSampleStyleSheet()

        story = []

        # =====================================================
        # TITLE
        # =====================================================

        story.append(

            Paragraph(

                "<b>PlantBrain AI Industrial Intelligence Report</b>",

                styles["Title"]

            )

        )

        story.append(
            Spacer(1, 15)
        )

        # =====================================================
        # REPORT INFO
        # =====================================================

        report_time = time.strftime(
            "%d-%m-%Y %H:%M:%S"
        )

        story.append(

            Paragraph(

                f"<b>Generated On :</b> {report_time}",

                styles["BodyText"]

            )

        )

        story.append(

            Paragraph(

                "<b>Generated By :</b> PlantBrain AI",

                styles["BodyText"]

            )

        )

        story.append(

            Paragraph(

                "<b>Report Type :</b> Industrial Intelligence Report",

                styles["BodyText"]

            )

        )

        story.append(
            Spacer(1, 20)
        )

        # =====================================================
        # REPORT INTRODUCTION
        # =====================================================

        story.append(

            Paragraph(

                "<b>Overview</b>",

                styles["Heading2"]

            )

        )

        story.append(

            Paragraph(

                "This report has been automatically generated by PlantBrain AI "
                "using document intelligence, compliance analysis, predictive "
                "maintenance, knowledge graph, semantic search, industrial AI "
                "copilot and machine learning powered analytics.",

                styles["BodyText"]

            )

        )

        story.append(
            Spacer(1, 20)
        )

        # =====================================================
        # DASHBOARD SNAPSHOT
        # =====================================================

        compliance_score = dashboard_state.get(
            "compliance_score",
            0
        )

        plant_health = dashboard_state.get(
            "health",
            "N/A"
        )

        risk_meter = dashboard_state.get(
            "risk_meter",
            0
        )

        ai_confidence = dashboard_state.get(
            "ai_confidence",
            0
        )

                # =====================================================
        # EXECUTIVE SUMMARY
        # =====================================================

        story.append(
            Paragraph(
                "<b>AI Executive Summary</b>",
                styles["Heading2"]
            )
        )

        summary = dashboard_state.get(
            "summary",
            "No Executive Summary Available."
        )

        story.append(
            Paragraph(
                summary.replace("\n", "<br/>"),
                styles["BodyText"]
            )
        )

        story.append(
            Spacer(1, 20)
        )

        # =====================================================
        # DASHBOARD SNAPSHOT
        # =====================================================

        story.append(
            Paragraph(
                "<b>Dashboard Snapshot</b>",
                styles["Heading2"]
            )
        )

        story.append(
            Paragraph(
                f"<b>Compliance Score :</b> {compliance_score}%",
                styles["BodyText"]
            )
        )

        story.append(
            Paragraph(
                f"<b>Plant Health :</b> {plant_health}",
                styles["BodyText"]
            )
        )

        story.append(
            Paragraph(
                f"<b>Risk Meter :</b> {risk_meter}%",
                styles["BodyText"]
            )
        )

        story.append(
            Paragraph(
                f"<b>AI Confidence :</b> {ai_confidence}%",
                styles["BodyText"]
            )
        )

        story.append(
            Spacer(1, 20)
        )

        # =====================================================
        # TODAY'S AI INSIGHT
        # =====================================================

        story.append(
            Paragraph(
                "<b>Today's AI Insight</b>",
                styles["Heading2"]
            )
        )

        insight = dashboard_state.get(
            "insight",
            "No AI Insight Available."
        )

        story.append(
            Paragraph(
                insight.replace("\n", "<br/>"),
                styles["BodyText"]
            )
        )

        story.append(
            Spacer(1, 20)
        )

        # =====================================================
        # AI PREDICTION
        # =====================================================

        story.append(
            Paragraph(
                "<b>Predictive Maintenance</b>",
                styles["Heading2"]
            )
        )

        prediction = dashboard_state.get(
            "prediction",
            "No Prediction Available."
        )

        story.append(
            Paragraph(
                prediction.replace("<br>", "<br/>"),
                styles["BodyText"]
            )
        )

        story.append(
            Spacer(1, 20)
        )

        # =====================================================
        # MAINTENANCE SCHEDULE
        # =====================================================

        story.append(
            Paragraph(
                "<b>Recommended Maintenance Schedule</b>",
                styles["Heading2"]
            )
        )

        schedule = dashboard_state.get(
            "schedule",
            {}
        )

        if schedule:

            for key, value in schedule.items():

                story.append(
                    Paragraph(
                        f"<b>{key.title()} :</b> {value}",
                        styles["BodyText"]
                    )
                )

        else:

            story.append(
                Paragraph(
                    "No Maintenance Schedule Available.",
                    styles["BodyText"]
                )
            )

        story.append(
            Spacer(1, 20)
        )

                # =====================================================
        # COMPLIANCE ISSUES
        # =====================================================

        story.append(
            Paragraph(
                "<b>Compliance Issues</b>",
                styles["Heading2"]
            )
        )

        compliance = get_compliance()

        if compliance:

            for issue, severity in compliance:

                story.append(
                    Paragraph(
                        f"• {issue} ({severity})",
                        styles["BodyText"]
                    )
                )

        else:

            story.append(
                Paragraph(
                    "No Compliance Issues Detected.",
                    styles["BodyText"]
                )
            )

        story.append(
            Spacer(1, 20)
        )

        # =====================================================
        # COMPLIANCE MAPPING
        # =====================================================

        story.append(
            Paragraph(
                "<b>Compliance Mapping</b>",
                styles["Heading2"]
            )
        )

        mapping = dashboard_state.get(
            "compliance_mapping",
            []
        )

        if mapping:

            for item in mapping:

                story.append(
                    Paragraph(
                        f"""
                        <b>Issue :</b> {item['issue']}<br/>
                        <b>Standard :</b> {item['standard']}<br/>
                        <b>Department :</b> {item['department']}<br/>
                        <b>Severity :</b> {item['severity']}
                        """,
                        styles["BodyText"]
                    )
                )

                story.append(
                    Spacer(1, 8)
                )

        else:

            story.append(
                Paragraph(
                    "No Compliance Mapping Available.",
                    styles["BodyText"]
                )
            )

        story.append(
            Spacer(1, 20)
        )

        # =====================================================
        # ROOT CAUSE ANALYSIS
        # =====================================================

        story.append(
            Paragraph(
                "<b>Root Cause Analysis (RCA)</b>",
                styles["Heading2"]
            )
        )

        rca = dashboard_state.get(
            "rca",
            {}
        )

        if rca:

            for key, value in rca.items():

                story.append(
                    Paragraph(
                        f"<b>{key.title()} :</b> {value}",
                        styles["BodyText"]
                    )
                )

        else:

            story.append(
                Paragraph(
                    "No Root Cause Analysis Available.",
                    styles["BodyText"]
                )
            )

        story.append(
            Spacer(1, 20)
        )

        # =====================================================
        # AI GENERATED WORK ORDER
        # =====================================================

        story.append(
            Paragraph(
                "<b>AI Generated Work Order</b>",
                styles["Heading2"]
            )
        )

        work_order = dashboard_state.get(
            "work_order",
            {}
        )

        if work_order:

            for key, value in work_order.items():

                story.append(
                    Paragraph(
                        f"<b>{key.title()} :</b> {value}",
                        styles["BodyText"]
                    )
                )

        else:

            story.append(
                Paragraph(
                    "No Work Order Generated.",
                    styles["BodyText"]
                )
            )

        story.append(
            Spacer(1, 20)
        )

        # =====================================================
        # AI RECOMMENDATIONS
        # =====================================================

        story.append(
            Paragraph(
                "<b>AI Recommendations</b>",
                styles["Heading2"]
            )
        )

        recommendations = dashboard_state.get(
            "recommendations",
            []
        )

        if recommendations:

            for item in recommendations:

                story.append(
                    Paragraph(
                        f"• {item}",
                        styles["BodyText"]
                    )
                )

        else:

            story.append(
                Paragraph(
                    "No Recommendations Available.",
                    styles["BodyText"]
                )
            )

        story.append(
            Spacer(1, 20)
        )

        # =====================================================
        # LESSONS LEARNED
        # =====================================================

        story.append(
            Paragraph(
                "<b>Lessons Learned</b>",
                styles["Heading2"]
            )
        )

        lessons = dashboard_state.get(
            "lessons",
            []
        )

        if lessons:

            if isinstance(lessons, list):

                for lesson in lessons:

                    story.append(
                        Paragraph(
                            f"• {lesson}",
                            styles["BodyText"]
                        )
                    )

            else:

                story.append(
                    Paragraph(
                        str(lessons),
                        styles["BodyText"]
                    )
                )

        else:

            story.append(
                Paragraph(
                    "No Lessons Available.",
                    styles["BodyText"]
                )
            )

        story.append(
            Spacer(1, 20)
        )

                # =====================================================
        # ROI SUMMARY
        # =====================================================

        story.append(
            Paragraph(
                "<b>Business ROI Summary</b>",
                styles["Heading2"]
            )
        )

        roi = dashboard_state.get(
            "roi",
            {}
        )

        story.append(
            Paragraph(
                f"<b>Documents Analysed :</b> {roi.get('documents',0)}",
                styles["BodyText"]
            )
        )

        story.append(
            Paragraph(
                f"<b>Time Saved :</b> {roi.get('time_saved',0)} Minutes",
                styles["BodyText"]
            )
        )

        story.append(
            Paragraph(
                f"<b>Downtime Saved :</b> {roi.get('downtime_saved',0)} Hours",
                styles["BodyText"]
            )
        )

        story.append(
            Paragraph(
                f"<b>Estimated Saving :</b> ₹{roi.get('money_saved',0)}",
                styles["BodyText"]
            )
        )

        story.append(
            Paragraph(
                f"<b>ROI :</b> {roi.get('roi',0)}%",
                styles["BodyText"]
            )
        )

        story.append(
            Spacer(1, 25)
        )

        # =====================================================
        # REPORT FOOTER
        # =====================================================

        story.append(
            Paragraph(
                "<b>Generated by PlantBrain AI Industrial Intelligence Platform</b>",
                styles["Heading3"]
            )
        )

        story.append(
            Paragraph(
                """
                This report has been automatically generated using
                Artificial Intelligence, Industrial RAG,
                Predictive Maintenance, Knowledge Graph,
                Compliance Analysis, Root Cause Analysis,
                Recommendation Engine and AI Copilot.
                """,
                styles["BodyText"]
            )
        )

        story.append(
            Spacer(1, 20)
        )

        story.append(
            Paragraph(
                f"Report Generated : {report_time}",
                styles["BodyText"]
            )
        )

        # =====================================================
        # BUILD PDF
        # =====================================================

        doc.build(story)

        print("=" * 70)
        print("PDF REPORT GENERATED SUCCESSFULLY")
        print("=" * 70)

        return send_from_directory(

            report_folder,

            "PlantBrain_AI_Report.pdf",

            as_attachment=True

        )

    # =====================================================
    # ERROR HANDLING
    # =====================================================

    except Exception as e:

        print("=" * 70)
        print("REPORT GENERATION ERROR")
        print(str(e))
        print("=" * 70)

        flash(

            f"Report Generation Failed : {str(e)}",

            "danger"

        )

        return redirect(
            url_for("dashboard")
        )
# ==========================================================
# DEMO MODE
# FINAL VERSION - PART 1
# ==========================================================

@app.route("/demo")
def demo_mode():

    try:

        dashboard_state["demo"] = True

        # =====================================================
        # DEMO KPI
        # =====================================================

        dashboard_state["health"] = "94% Healthy"

        dashboard_state["risk_meter"] = 18

        dashboard_state["compliance_score"] = 96

        dashboard_state["ai_confidence"] = 98

        dashboard_state["response_time"] = 0.82

                # =====================================================
        # DEMO AI INSIGHT
        # =====================================================

        dashboard_state["insight"] = """
🟢 AI DEMO MODE

Plant operating normally.

Preventive maintenance strategy is working.

No critical compliance violations detected.
"""

        # =====================================================
        # DEMO PREDICTION
        # =====================================================

        dashboard_state["prediction"] = """
🟢 Boiler Pump : Healthy<br>
🟢 Cooling Tower : Healthy<br>
🟠 Conveyor Motor : Preventive Maintenance Recommended<br>
🟢 Air Compressor : Healthy
"""

        # =====================================================
        # DEMO MAINTENANCE SCHEDULE
        # =====================================================

        dashboard_state["schedule"] = {

            "equipment": "Conveyor Motor",

            "status": "Preventive Maintenance",

            "date": "Within 15 Days",

            "priority": "Medium"

        }

        # =====================================================
        # DEMO ROOT CAUSE ANALYSIS
        # =====================================================

        dashboard_state["rca"] = {

            "equipment": "Conveyor Motor",

            "root_cause": "Bearing Wear",

            "failure": "Abnormal Vibration",

            "impact": "Minor Production Delay",

            "recommendation": "Replace Bearing"

        }

        # =====================================================
        # DEMO WORK ORDER
        # =====================================================

        dashboard_state["work_order"] = {

            "work_order": "WO-2026-001",

            "equipment": "Conveyor Motor",

            "priority": "Medium",

            "assigned_to": "Maintenance Team",

            "status": "Scheduled"

        }

        # =====================================================
        # DEMO RECOMMENDATIONS
        # =====================================================

        dashboard_state["recommendations"] = [

            "Inspect Conveyor Motor bearings.",

            "Lubricate moving components.",

            "Verify safety compliance.",

            "Schedule preventive maintenance.",

            "Generate audit report."

        ]

                # =====================================================
        # DEMO LESSONS LEARNED
        # =====================================================

        dashboard_state["lessons"] = [

            "Preventive maintenance reduces downtime.",

            "Regular compliance audits improve plant safety.",

            "Bearing replacement before failure saves repair cost.",

            "AI prediction helps avoid unexpected breakdowns.",

            "Knowledge Graph improves maintenance decisions."

        ]

        # =====================================================
        # DEMO COMPLIANCE MAPPING
        # =====================================================

        dashboard_state["compliance_mapping"] = [

            {

                "issue": "Missing Lubrication Record",

                "standard": "ISO 14224",

                "department": "Maintenance",

                "severity": "Medium"

            },

            {

                "issue": "Fire Extinguisher Inspection Pending",

                "standard": "OSHA",

                "department": "Safety",

                "severity": "Low"

            }

        ]

        # =====================================================
        # DEMO FAILURE TREND
        # =====================================================

        dashboard_state["trend"] = {

            "Boiler Pump": 1,

            "Cooling Tower": 0,

            "Conveyor Motor": 3,

            "Air Compressor": 1

        }

        # =====================================================
        # DEMO ROI
        # =====================================================

        dashboard_state["roi"] = {

            "documents": 25,

            "time_saved": 875,

            "downtime_saved": 48,

            "money_saved": 2400000,

            "roi": 280

        }

        # =====================================================
        # DEMO EXECUTIVE SUMMARY
        # =====================================================

        dashboard_state["summary"] = """
<h4>PlantBrain AI Executive Summary</h4>

<ul>

<li><b>Documents Analysed :</b> 25</li>

<li><b>Equipment :</b> Boiler Pump, Conveyor Motor, Cooling Tower</li>

<li><b>Compliance Score :</b> 96%</li>

<li><b>Plant Health :</b> 94% Healthy</li>

<li><b>Risk Meter :</b> 18%</li>

<li><b>AI Confidence :</b> 98%</li>

<li><b>Estimated Downtime Saved :</b> 48 Hours</li>

<li><b>Estimated Financial Saving :</b> ₹24,00,000</li>

</ul>

<hr>

<h4>AI Recommendation</h4>

<ul>

<li>Continue preventive maintenance strategy.</li>

<li>Perform weekly compliance audits.</li>

<li>Monitor Conveyor Motor vibration.</li>

<li>Generate audit package before inspection.</li>

</ul>
"""

        # =====================================================
        # DEMO COMPLIANCE MESSAGE
        # =====================================================

        dashboard_state["compliance_ai"] = (
            "Demo Mode Active - Compliance report generated successfully."
        )

        print("=" * 70)
        print("PLANTBRAIN DEMO MODE LOADED")
        print("=" * 70)

        flash(
            "PlantBrain Demo Mode Activated Successfully!",
            "success"
        )

        return redirect(
            url_for("dashboard")
        )

    # =====================================================
    # ERROR HANDLING
    # =====================================================

    except Exception as e:

        print("=" * 70)
        print("DEMO MODE ERROR")
        print(str(e))
        print("=" * 70)

        flash(
            f"Demo Mode Error : {str(e)}",
            "danger"
        )

        return redirect(
            url_for("dashboard")
        )
# ==========================================================
# DELETE DOCUMENT
# FINAL VERSION - PART 1
# ==========================================================
@app.route("/view-document/<int:id>")
def view_document(id):

    return send_file(
        get_document_path(id)
    )

@app.route("/delete/<int:document_id>")
def delete_document_route(document_id):

    try:

        # =====================================================
        # FETCH DOCUMENT
        # =====================================================

        documents = get_documents()

        selected_document = None

        for row in documents:

            if row[0] == document_id:

                selected_document = row

                break

        if selected_document is None:

            flash(
                "Document not found.",
                "warning"
            )

            return redirect(
                url_for("dashboard")
            )

        filename = selected_document[1]

        filepath = os.path.join(

            app.config["UPLOAD_FOLDER"],

            filename

        )

                # =====================================================
        # DELETE FROM DATABASE
        # =====================================================

        delete_document(document_id)

        # =====================================================
        # DELETE FROM CHROMA VECTOR DATABASE
        # =====================================================

        try:

            delete_document_vectors(filename)

            print("✓ Chroma vectors deleted.")

        except Exception as e:

            print("Chroma Delete Error :", e)

        # =====================================================
        # DELETE PDF FILE
        # =====================================================

        if os.path.exists(filepath):

            try:

                os.remove(filepath)

                print("✓ PDF deleted.")

            except Exception as e:

                print("PDF Delete Error :", e)

        # =====================================================
        # REBUILD KNOWLEDGE GRAPH
        # =====================================================

        all_entities = get_entities()

        all_compliance = get_compliance()

        build_graph(
            all_entities,
            all_compliance
        )

        generate_graph(
            all_entities,
            all_compliance
        )

        # =====================================================
        # RESET DASHBOARD IF NO DOCUMENTS LEFT
        # =====================================================

        if get_document_count() == 0:

            dashboard_state["summary"] = ""

            dashboard_state["prediction"] = ""

            dashboard_state["health"] = "100% Healthy"

            dashboard_state["risk"] = ""

            dashboard_state["risk_meter"] = 0

            dashboard_state["schedule"] = {}

            dashboard_state["rca"] = {}

            dashboard_state["insight"] = ""

            dashboard_state["recommendations"] = []

            dashboard_state["compliance_score"] = 100

            dashboard_state["compliance_ai"] = ""

            dashboard_state["lessons"] = []

            dashboard_state["trend"] = {}

            dashboard_state["incident"] = {}

            dashboard_state["compliance_mapping"] = []

            dashboard_state["work_order"] = {}

            dashboard_state["failure_count"] = {}

            dashboard_state["ai_confidence"] = 0

            dashboard_state["demo"] = False

            dashboard_state["trend_equipment"] = ""

            dashboard_state["common_issue"] = ""

            dashboard_state["response_time"] = 0

            dashboard_state["roi"] = {

                "documents": 0,
                "time_saved": 0,
                "downtime_saved": 0,
                "money_saved": 0,
                "roi": 0

            }

                # =====================================================
        # SUCCESS LOG
        # =====================================================

        print("=" * 70)
        print("DOCUMENT DELETED SUCCESSFULLY")
        print(f"Deleted Document : {filename}")
        print("=" * 70)

        # =====================================================
        # SUCCESS MESSAGE
        # =====================================================

        flash(

            f"{filename} deleted successfully.",

            "success"

        )

        # =====================================================
        # REDIRECT TO DASHBOARD
        # =====================================================

        return redirect(
            url_for("dashboard")
        )

    # =====================================================
    # ERROR HANDLING
    # =====================================================

    except Exception as e:

        print("=" * 70)
        print("DELETE DOCUMENT ERROR")
        print(str(e))
        print("=" * 70)

        flash(

            f"Delete Failed : {str(e)}",

            "danger"

        )

        return redirect(
            url_for("dashboard")
        )
# ==========================================================
# DOWNLOAD KNOWLEDGE GRAPH
# FINAL VERSION - PART 1
# ==========================================================

@app.route("/download-graph/<string:filetype>")
def download_graph(filetype):

    try:

        graph_folder = "graph"

        os.makedirs(
            graph_folder,
            exist_ok=True
        )

        # =====================================================
        # Supported Types
        # =====================================================

        allowed = [

            "png",
            "json",
            "graphml"

        ]

        if filetype.lower() not in allowed:

            flash(

                "Invalid graph format.",

                "danger"

            )

            return redirect(
                url_for("dashboard")
            )

                # =====================================================
        # PNG DOWNLOAD
        # =====================================================

        if filetype.lower() == "png":

            filepath = os.path.join(
                graph_folder,
                "knowledge_graph.png"
            )

            if not os.path.exists(filepath):

                flash(
                    "Knowledge Graph PNG not found.",
                    "warning"
                )

                return redirect(
                    url_for("dashboard")
                )

            return send_from_directory(

                graph_folder,

                "knowledge_graph.png",

                as_attachment=True

            )

        # =====================================================
        # JSON DOWNLOAD
        # =====================================================

        elif filetype.lower() == "json":

            filepath = os.path.join(
                graph_folder,
                "knowledge_graph.json"
            )

            if not os.path.exists(filepath):

                flash(
                    "Knowledge Graph JSON not found.",
                    "warning"
                )

                return redirect(
                    url_for("dashboard")
                )

            return send_from_directory(

                graph_folder,

                "knowledge_graph.json",

                as_attachment=True

            )

        # =====================================================
        # GRAPHML DOWNLOAD
        # =====================================================

        elif filetype.lower() == "graphml":

            filepath = os.path.join(
                graph_folder,
                "knowledge_graph.graphml"
            )

            if not os.path.exists(filepath):

                flash(
                    "Knowledge Graph GraphML not found.",
                    "warning"
                )

                return redirect(
                    url_for("dashboard")
                )

            return send_from_directory(

                graph_folder,

                "knowledge_graph.graphml",

                as_attachment=True

            )

                # =====================================================
        # DOWNLOAD SUCCESS LOG
        # =====================================================

        print("=" * 70)
        print("KNOWLEDGE GRAPH DOWNLOADED")
        print(f"Format : {filetype.upper()}")
        print("=" * 70)

    # =====================================================
    # ERROR HANDLING
    # =====================================================

    except Exception as e:

        print("=" * 70)
        print("GRAPH DOWNLOAD ERROR")
        print(str(e))
        print("=" * 70)

        flash(

            f"Graph Download Failed : {str(e)}",

            "danger"

        )

        return redirect(
            url_for("dashboard")
        )
    
if __name__ == "__main__":
    app.run(debug=True)
        