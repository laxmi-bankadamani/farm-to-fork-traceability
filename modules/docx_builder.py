from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from datetime import datetime
import os

def build_docx(farm_data, compliance_results, summary, narrative, qr_image_path, output_path):
    doc = Document()
    for section in doc.sections:
        section.top_margin = Inches(1)
        section.bottom_margin = Inches(1)
        section.left_margin = Inches(1.2)
        section.right_margin = Inches(1.2)

    # Title
    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = title.add_run("FARM-TO-FORK TRACEABILITY REPORT")
    run.bold = True; run.font.size = Pt(18)
    run.font.color.rgb = RGBColor(0x1B, 0x5E, 0x20)

    doc.add_paragraph(f"Generated: {datetime.now().strftime('%d %B %Y, %H:%M IST')}").alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.add_paragraph(f"FSSAI MRL Compliance Certificate | Crop: {farm_data['crop'].upper()}").alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.add_paragraph()

    # Farm table
    doc.add_heading("FARM IDENTITY", level=2)
    t = doc.add_table(rows=1, cols=2); t.style = "Table Grid"
    t.rows[0].cells[0].text = "Field"; t.rows[0].cells[1].text = "Details"
    for cell in t.rows[0].cells:
        cell.paragraphs[0].runs[0].bold = True
    for field, value in [
        ("Farmer Name", farm_data["farmer_name"]),
        ("Location", farm_data["location"]),
        ("Crop", farm_data["crop"]),
        ("Area (Acres)", str(farm_data["area_acres"])),
        ("Sowing Date", farm_data["sowing_date"]),
        ("Harvest Date", farm_data["harvest_date"]),
        ("Water Source", farm_data["water_source"]),
        ("Soil Type", farm_data["soil_type"]),
        ("Fertilisers", farm_data["fertilisers"]),
    ]:
        row = t.add_row().cells
        row[0].text = field; row[1].text = value
    doc.add_paragraph()

    # Compliance table
    doc.add_heading("FSSAI MRL COMPLIANCE RESULTS", level=2)
    ct = doc.add_table(rows=1, cols=5); ct.style = "Table Grid"
    for i, h in enumerate(["Pesticide", "Applied (ppm)", "MRL Limit (ppm)", "Schedule", "Status"]):
        cell = ct.rows[0].cells[i]; cell.text = h
        cell.paragraphs[0].runs[0].bold = True
    for r in compliance_results:
        row = ct.add_row().cells
        row[0].text = r.pesticide
        row[1].text = str(r.applied_dose_ppm)
        row[2].text = str(r.mrl_limit_ppm) if r.mrl_limit_ppm else "N/A"
        row[3].text = r.fssai_schedule
        run = row[4].paragraphs[0].add_run(r.status)
        run.font.color.rgb = (
            RGBColor(0x1B,0x5E,0x20) if r.status=="PASS"
            else RGBColor(0xB7,0x1C,0x1C) if r.status=="FAIL"
            else RGBColor(0xE6,0x5C,0x00)
        )
    doc.add_paragraph()

    # Status banner
    banner = doc.add_paragraph(); banner.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = banner.add_run(f"OVERALL STATUS: {summary['overall_status']}")
    run.bold = True; run.font.size = Pt(14)
    run.font.color.rgb = RGBColor(0x1B,0x5E,0x20) if summary["overall_status"]=="COMPLIANT" else RGBColor(0xB7,0x1C,0x1C)
    doc.add_paragraph()

    # Narrative
    doc.add_heading("DETAILED TRACEABILITY NARRATIVE", level=2)
    for para in narrative.split("\n\n"):
        if para.strip():
            doc.add_paragraph(para.strip())
    doc.add_paragraph()

    # QR Code
    doc.add_heading("DIGITAL VERIFICATION", level=2)
    qr_para = doc.add_paragraph(); qr_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    if os.path.exists(qr_image_path):
        qr_para.add_run().add_picture(qr_image_path, width=Inches(2))
    doc.add_paragraph("Scan QR code to verify digital report").alignment = WD_ALIGN_PARAGRAPH.CENTER

    # Footer
    doc.add_paragraph()
    foot = doc.add_paragraph("Report generated based on farmer-declared inputs cross-verified against FSSAI MRL Compendium. Not a substitute for laboratory testing. | Farm-to-Fork Traceability System v1.0")
    foot.runs[0].font.size = Pt(8); foot.runs[0].font.color.rgb = RGBColor(0x75,0x75,0x75)

    doc.save(output_path)
    return output_path