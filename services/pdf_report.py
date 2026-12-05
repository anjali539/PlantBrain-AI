from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer
)

from reportlab.lib.styles import getSampleStyleSheet


def generate_pdf_report(
        filename,
        summary,
        compliance_score,
        risk,
        health,
        prediction
):

    pdf_file = f"reports/{filename}.pdf"

    doc = SimpleDocTemplate(pdf_file)

    styles = getSampleStyleSheet()

    content = []

    content.append(
        Paragraph(
            "PlantBrain AI Industrial Report",
            styles["Title"]
        )
    )

    content.append(Spacer(1,12))

    content.append(
        Paragraph(
            f"<b>Compliance Score:</b> {compliance_score}%",
            styles["Normal"]
        )
    )

    content.append(
        Paragraph(
            f"<b>Health:</b> {health}",
            styles["Normal"]
        )
    )

    content.append(
        Paragraph(
            f"<b>Risk:</b> {risk}",
            styles["Normal"]
        )
    )

    content.append(
        Paragraph(
            f"<b>Prediction:</b> {prediction}",
            styles["Normal"]
        )
    )

    content.append(Spacer(1,20))

    content.append(
        Paragraph(
            summary,
            styles["BodyText"]
        )
    )

    doc.build(content)

    return pdf_file