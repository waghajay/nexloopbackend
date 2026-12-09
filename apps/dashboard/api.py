from ninja import Router
from ninja.errors import HttpError
from django.shortcuts import get_object_or_404
from django.db.models import Sum

from apps.core.auth import JWTAuth
from apps.accounts.models import User
from apps.applications.models import InternshipApplication
from apps.payments.models import Payment
from apps.documents.models import Document
from apps.notifications.models import Notification

router = Router(tags=["Dashboard"])

@router.get("/student/", auth=JWTAuth())
def student_dashboard(request):
    user = request.auth
    if user.role != "student":
        raise HttpError(403, "Only students can access this dashboard")

    profile = user.student_profile
    application = InternshipApplication.objects.filter(student=profile).first()
    
    if not application:
        return {"message": "No active application found"}

    # Payment summary
    payments = Payment.objects.filter(application=application)
    first_payment = payments.filter(installment_type="first").first()
    second_payment = payments.filter(installment_type="second").first()

    # Documents
    documents = Document.objects.filter(application=application, is_valid=True)
    offer_letter = documents.filter(document_type="offer_letter").first()
    certificate = documents.filter(document_type="certificate").first()

    # Notifications
    unread_count = Notification.objects.filter(user=user, is_read=False).count()

    return {
        "profile": {
            "name": f"{user.first_name} {user.last_name}",
            "email": user.email,
            "email_verified": profile.email_verified
        },
        "application": {
            "id": application.id,
            "status": application.status,
            "program": application.internship_program.title,
            "domain": application.internship_program.domain,
            "start_date": application.college_schedule.start_date if application.college_schedule else None,
            "end_date": application.college_schedule.end_date if application.college_schedule else None,
        },
        "payments": {
            "first_installment": {
                "status": first_payment.status if first_payment else "not_started",
                "amount": str(application.first_installment_amount)
            },
            "second_installment": {
                "status": second_payment.status if second_payment else "not_started",
                "amount": str(application.second_installment_amount)
            }
        },
        "documents": {
            "offer_letter": {
                "available": offer_letter is not None,
                "document_id": offer_letter.document_id if offer_letter else None
            },
            "certificate": {
                "available": certificate is not None,
                "document_id": certificate.document_id if certificate else None
            }
        },
        "unread_notifications": unread_count
    }


@router.get("/admin/stats/", auth=JWTAuth())
def admin_dashboard_stats(request):
    user = request.auth
    if user.role != "admin":
        raise HttpError(403, "Only admins can access this dashboard")

    total_students = User.objects.filter(role="student").count()
    total_applications = InternshipApplication.objects.count()
    total_enrolled = InternshipApplication.objects.filter(status="enrolled").count()
    
    # Calculate total revenue from completed payments
    total_revenue = Payment.objects.filter(status="completed").aggregate(Sum("amount"))["amount__sum"] or 0

    return {
        "total_students": total_students,
        "total_applications": total_applications,
        "total_enrolled": total_enrolled,
        "total_revenue": str(total_revenue),
        "recent_applications": list(
            InternshipApplication.objects.order_by("-created_at")[:5].values(
                "id", "student__user__first_name", "student__user__last_name", 
                "internship_program__title", "status", "created_at"
            )
        )
    }