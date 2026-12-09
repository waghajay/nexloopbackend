import io
import os
from datetime import datetime
from django.conf import settings
from django.db import transaction
from django.core.files.base import ContentFile
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import inch
from reportlab.lib.colors import HexColor
import qrcode
from io import BytesIO

from .models import Document, DocumentSequence
from apps.applications.models import InternshipApplication

def generate_document_id(document_type: str) -> str:
    """Generates a unique Document ID like NXL-PINCL-OL-2026-00001"""
    with transaction.atomic():
        seq, created = DocumentSequence.objects.select_for_update().get_or_create(
            document_type=document_type,
            defaults={"last_sequence": 0}
        )
        seq.last_sequence += 1
        seq.save()
        
        prefix = "OL" if document_type == "offer_letter" else "CC"
        year = datetime.now().year
        return f"NXL-PINCL-{prefix}-{year}-{seq.last_sequence:05d}"


def generate_qr_code(url: str) -> ContentFile:
    """Generates a QR code image for a given URL."""
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=10,
        border=4,
    )
    qr.add_data(url)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    
    buffer = BytesIO()
    img.save(buffer, format="PNG")
    return ContentFile(buffer.getvalue())


def generate_pdf(application: InternshipApplication, document_type: str, doc_id: str) -> ContentFile:
    """Generates the PDF using ReportLab with a professional industry-standard layout."""
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.platypus import Paragraph
    from reportlab.lib.enums import TA_JUSTIFY

    buffer = BytesIO()
    p = canvas.Canvas(buffer, pagesize=A4)
    
    # --- Data Preparation ---
    student_name = f"{application.student.user.first_name} {application.student.user.last_name}"
    program_title = application.internship_program.title
    domain = application.internship_program.domain
    duration = application.internship_program.duration_weeks
    college_name = application.college.name
    start_date = application.college_schedule.start_date.strftime('%B %d, %Y') if application.college_schedule else "TBD"
    end_date = application.college_schedule.end_date.strftime('%B %d, %Y') if application.college_schedule else "TBD"
    
    # --- Header ---
    p.setFont("Helvetica-Bold", 24)
    p.setFillColor(HexColor("#1a237e"))
    p.drawCentredString(A4[0]/2, A4[1] - 1*inch, "NEXLOOP EduTech")
    
    p.setFont("Helvetica", 12)
    p.setFillColor(HexColor("#555555"))
    p.drawCentredString(A4[0]/2, A4[1] - 1.25*inch, "In Partnership with Pinnacle Technologies")
    
    p.setStrokeColor(HexColor("#1a237e"))
    p.setLineWidth(2)
    p.line(1*inch, A4[1] - 1.5*inch, A4[0] - 1*inch, A4[1] - 1.5*inch)

    # --- Document Title ---
    p.setFont("Helvetica-Bold", 18)
    p.setFillColor(HexColor("#000000"))
    title = "OFFER LETTER" if document_type == "offer_letter" else "COMPLETION CERTIFICATE"
    p.drawCentredString(A4[0]/2, A4[1] - 2.2*inch, title)
    
    # --- Meta Info ---
    p.setFont("Helvetica", 11)
    p.drawString(1*inch, A4[1] - 2.7*inch, f"Document ID: {doc_id}")
    p.drawString(1*inch, A4[1] - 2.9*inch, f"Date: {datetime.now().strftime('%B %d, %Y')}")
    
    # --- Body Content (Justified Text) ---
    styles = getSampleStyleSheet()
    body_style = ParagraphStyle(
        'BodyText',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=11,
        leading=16,
        alignment=TA_JUSTIFY
    )

    content_y = A4[1] - 3.5*inch

    if document_type == "offer_letter":
        salutation = f"Dear {student_name},"
        body_text = (
            f"We are pleased to offer you a position in the <b>{program_title}</b> program at NEXLOOP EduTech, "
            f"in partnership with Pinnacle Technologies, for the domain of <b>{domain}</b>.<br/><br/>"
            f"This internship is scheduled to commence on <b>{start_date}</b> and conclude on <b>{end_date}</b>, "
            f"spanning a total duration of <b>{duration} weeks</b>.<br/><br/>"
            f"During this program, you will have the opportunity to work on real-world projects, enhance your technical skills, "
            f"and gain invaluable industry experience. We look forward to your active participation and contributions.<br/><br/>"
            f"We congratulate you on this achievement and wish you a highly rewarding internship ahead."
        )
    else:
        salutation = f"To Whom It May Concern,"
        body_text = (
            f"This is to certify that <b>{student_name}</b>, a student of <b>{college_name}</b>, has successfully completed "
            f"the <b>{program_title}</b> program at NEXLOOP EduTech, in partnership with Pinnacle Technologies.<br/><br/>"
            f"The internship was conducted in the domain of <b>{domain}</b> for a duration of <b>{duration} weeks</b>, "
            f"commencing on <b>{start_date}</b> and concluding on <b>{end_date}</b>.<br/><br/>"
            f"Throughout the internship, {student_name} demonstrated excellent dedication and a strong willingness to learn. "
            f"We wish them the very best in all their future endeavors."
        )

    # Draw Salutation
    p.setFont("Helvetica-Bold", 12)
    p.drawString(1*inch, content_y, salutation)

    # Draw Body Paragraph
    p_wrap = Paragraph(body_text, body_style)
    w, h = p_wrap.wrap(A4[0] - 2*inch, 400)
    p_wrap.drawOn(p, 1*inch, content_y - h - 10)

    # --- Signatures ---
    sig_y = 2.5*inch
    p.setFont("Helvetica-Bold", 11)
    p.drawString(1.5*inch, sig_y - 0.2*inch, "Pinnacle Technologies")
    p.setStrokeColor(HexColor("#000000"))
    p.setLineWidth(1)
    p.line(1.5*inch, sig_y, 3*inch, sig_y)
    p.setFont("Helvetica", 10)
    p.drawString(1.5*inch, sig_y - 0.4*inch, "Authorized Signatory")
    
    p.setFont("Helvetica-Bold", 11)
    p.drawString(A4[0] - 3*inch, sig_y - 0.2*inch, "NEXLOOP EduTech")
    p.line(A4[0] - 3*inch, sig_y, A4[0] - 1.5*inch, sig_y)
    p.setFont("Helvetica", 10)
    p.drawString(A4[0] - 3*inch, sig_y - 0.4*inch, "Authorized Signatory")

    # --- QR Code ---
    verify_url = f"{settings.FRONTEND_URL}/verify/{doc_id}"
    qr = qrcode.make(verify_url)
    qr_buffer = BytesIO()
    qr.save(qr_buffer, format='PNG')
    
    from reportlab.lib.utils import ImageReader
    p.drawImage(ImageReader(qr_buffer), A4[0] - 2.5*inch, 0.5*inch, width=1.2*inch, height=1.2*inch)
    
    p.save()
    return ContentFile(buffer.getvalue())

def generate_document_for_application(application: InternshipApplication, document_type: str) -> Document:
    """Main entry point: Creates the ID, PDF, QR, and Document record."""
    # 1. Idempotency check: prevent duplicates
    if Document.objects.filter(application=application, document_type=document_type, is_valid=True).exists():
        return Document.objects.get(application=application, document_type=document_type, is_valid=True)

    # 2. Generate unique ID
    doc_id = generate_document_id(document_type)
    
    # 3. Generate PDF
    pdf_content = generate_pdf(application, document_type, doc_id)
    
    # 4. Generate QR Code Image
    verify_url = f"{settings.FRONTEND_URL}/verify/{doc_id}"
    qr_content = generate_qr_code(verify_url)
    
    # 5. Save Document
    file_name = f"{document_type}_{doc_id}.pdf"
    
    document = Document.objects.create(
        application=application,
        document_type=document_type,
        document_id=doc_id,
        file_name=file_name,
        verification_url=verify_url
    )
    document.file.save(file_name, pdf_content, save=True)
    document.qr_code.save(f"qr_{doc_id}.png", qr_content, save=True)
    
    return document