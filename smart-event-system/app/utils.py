from fpdf import FPDF
import os

def generate_certificate(student_name, event_name, event_date, reg_id):
    pdf = FPDF(orientation="L", unit="mm", format="A4")
    pdf.add_page()

    # Background color
    pdf.set_fill_color(240, 248, 255)
    pdf.rect(0, 0, 297, 210, "F")

    # Border
    pdf.set_draw_color(0, 71, 171)
    pdf.set_line_width(3)
    pdf.rect(10, 10, 277, 190)

    # Inner border
    pdf.set_line_width(1)
    pdf.rect(14, 14, 269, 182)

    # Title
    pdf.set_font("Helvetica", "B", 36)
    pdf.set_text_color(0, 71, 171)
    pdf.set_xy(0, 30)
    pdf.cell(297, 20, "CERTIFICATE OF PARTICIPATION", align="C")

    # Subtitle
    pdf.set_font("Helvetica", "", 16)
    pdf.set_text_color(100, 100, 100)
    pdf.set_xy(0, 55)
    pdf.cell(297, 10, "This is proudly presented to", align="C")

    # Student Name
    pdf.set_font("Helvetica", "B", 30)
    pdf.set_text_color(20, 20, 20)
    pdf.set_xy(0, 70)
    pdf.cell(297, 20, student_name, align="C")

    # Divider line
    pdf.set_draw_color(0, 71, 171)
    pdf.set_line_width(0.5)
    pdf.line(60, 93, 237, 93)

    # Body text
    pdf.set_font("Helvetica", "", 14)
    pdf.set_text_color(60, 60, 60)
    pdf.set_xy(0, 98)
    pdf.cell(297, 10, "for successfully participating in", align="C")

    # Event Name
    pdf.set_font("Helvetica", "B", 22)
    pdf.set_text_color(0, 71, 171)
    pdf.set_xy(0, 112)
    pdf.cell(297, 12, event_name, align="C")

    # Date
    pdf.set_font("Helvetica", "", 13)
    pdf.set_text_color(80, 80, 80)
    pdf.set_xy(0, 128)
    pdf.cell(297, 10, f"held on  {event_date}", align="C")

    # Signature line
    pdf.set_draw_color(0, 0, 0)
    pdf.set_line_width(0.5)
    pdf.line(100, 170, 197, 170)
    pdf.set_font("Helvetica", "I", 12)
    pdf.set_text_color(80, 80, 80)
    pdf.set_xy(0, 172)
    pdf.cell(297, 8, "Authorized Signature", align="C")

    # Footer
    pdf.set_font("Helvetica", "", 9)
    pdf.set_text_color(150, 150, 150)
    pdf.set_xy(0, 192)
    pdf.cell(297, 8, f"Certificate ID: CERT-{reg_id}  |  Smart Event Management System", align="C")

    # Save
    cert_folder = os.path.abspath("certificates")
    os.makedirs(cert_folder, exist_ok=True)
    filename = f"certificate_{reg_id}.pdf"
    filepath = os.path.join(cert_folder, filename)
    pdf.output(filepath)

    return filename