from ninja import Router
from ninja.errors import HttpError
from django.shortcuts import get_object_or_404
from django.http import FileResponse

from apps.core.auth import JWTAuth
from apps.applications.models import InternshipApplication
from .models import Document, DocumentVerification
from .schemas import VerificationOut

router = Router(tags=["Documents"])

@router.get("/download/{document_type}/", auth=JWTAuth())
def download_document(request, document_type: str):
    user = request.auth
    if user.role != "student":
        raise HttpError(403, "Only students can download their documents")
        
    application = InternshipApplication.objects.filter(student__user=user).first()
    if not application:
        raise HttpError(404, "Application not found")

    document = Document.objects.filter(application=application, document_type=document_type, is_valid=True).first()
    
    if not document:
        raise HttpError(404, f"{document_type.replace('_', ' ').title()} not found. Please ensure your payment is complete.")
    
    # Ensure the file actually exists on disk
    if not document.file or not document.file.storage.exists(document.file.name):
        raise HttpError(500, "Document file is missing from storage.")

    return FileResponse(
        document.file.open("rb"),
        as_attachment=True,
        filename=document.file_name,
        content_type="application/pdf"
    )

# --- Public Verification Endpoint ---

@router.get("/verify/{document_id}/", auth=None, response=VerificationOut)
def verify_document(request, document_id: str):
    """Public endpoint for anyone to verify a document by scanning the QR code."""
    document = Document.objects.filter(document_id=document_id).first()
    
    # Log the verification attempt
    ip = request.META.get("REMOTE_ADDR")
    ua = request.META.get("HTTP_USER_AGENT", "")
    
    if not document:
        DocumentVerification.objects.create(
            document=None,  # This will fail if document is required
            ip_address=ip, user_agent=ua, is_valid=False
        )
        raise HttpError(404, "Document not found")

    # Log verification
    DocumentVerification.objects.create(
        document=document,
        ip_address=ip,
        user_agent=ua,
        is_valid=document.is_valid
    )

    app = document.application
    
    return {
        "document_id": document.document_id,
        "document_type": document.document_type,
        "student_name": f"{app.student.user.first_name} {app.student.user.last_name}",
        "internship_domain": app.internship_program.domain,
        "issue_date": document.issued_at.strftime("%Y-%m-%d"),
        "issuing_organizations": ["NEXLOOP EduTech", "Pinnacle Technologies"],
        "is_valid": document.is_valid,
        "revoked": not document.is_valid,
        "revoked_reason": document.revoked_reason if not document.is_valid else None,
    }