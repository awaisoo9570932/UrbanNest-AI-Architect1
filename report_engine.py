"""PDF report creation."""
from io import BytesIO
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet

def create_pdf_report(project):
    buffer=BytesIO()
    doc=SimpleDocTemplate(buffer,pagesize=A4)
    styles=getSampleStyleSheet()
    story=[Paragraph("UrbanNest AI Architect — Project Estimate",styles["Title"]),
           Spacer(1,14),Paragraph("Indicative planning report. Not a valuation certificate or approved engineering design.",styles["Normal"]),
           Spacer(1,14)]
    rows=[["Item","Estimate"],["Society",str(project.get("society","—"))],
          ["Plot Size",f"{project.get('plot_marla',0):,.2f} Marla"],
          ["Covered Area",f"{project.get('covered_area_sqft',0):,.0f} sq.ft."],
          ["Floors",str(project.get("floors","—"))],
          ["Estimated Land Value",f"PKR {project.get('land_value',0):,.0f}"],
          ["Estimated Construction Cost",f"PKR {project.get('build_cost',0):,.0f}"]]
    table=Table(rows,colWidths=[190,300])
    table.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor("#1E293B")),
        ("TEXTCOLOR",(0,0),(-1,0),colors.white),("GRID",(0,0),(-1,-1),.5,colors.grey),
        ("PADDING",(0,0),(-1,-1),8)]))
    story.append(table); doc.build(story); buffer.seek(0); return buffer
