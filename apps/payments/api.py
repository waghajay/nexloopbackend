from ninja import Router
from ninja.errors import HttpError
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.conf import settings

from apps.core.auth import JWTAuth
from apps.applications.models import InternshipApplication
from .models import Payment, SecondInstallmentCampaign
from .schemas import PaymentInitiateOut, PaymentVerifyIn, PaymentHistoryOut, CampaignPublishIn
from . import services

router = Router(tags=["Payments"])

# --- Student Endpoints ---

@router.post("/first-initiate/", auth=JWTAuth(), response=PaymentInitiateOut)
def initiate_first_installment(request):
    user = request.auth
    if user.role != "student":
        raise HttpError(403, "Only students can make payments")
    
    application = InternshipApplication.objects.filter(student__user=user).first()
    if not application:
        raise HttpError(404, "Application not found")
        
    if not application.student.email_verified:
        raise HttpError(400, "Please verify your email before making payment")
        
    if application.status not in ["pending", "email_verified", "first_payment_pending"]:
        raise HttpError(400, "Application not in a valid state for first payment")
        
    # Check if already paid
    completed_payment = Payment.objects.filter(application=application, installment_type="first", status="completed").first()
    if completed_payment:
        raise HttpError(400, "First installment already paid")

    # Check if a pending payment already exists
    existing_pending = Payment.objects.filter(application=application, installment_type="first", status="pending").first()
    if existing_pending:
        # Reuse the existing order
        return {
            "order_id": existing_pending.razorpay_order_id,
            "amount": int(existing_pending.amount * 100),
            "currency": "INR",
            "application_id": application.id,
            "razorpay_key": settings.RAZORPAY_KEY_ID
        }

    # Create a fresh Razorpay Order
    amount = application.first_installment_amount
    order = services.create_razorpay_order(amount, f"app_{application.id}_first")

    Payment.objects.create(
        application=application,
        installment_type="first",
        amount=amount,
        razorpay_order_id=order["id"],
        status="pending"
    )

    return {
        "order_id": order["id"],
        "amount": order["amount"],
        "currency": order["currency"],
        "application_id": application.id,
        "razorpay_key": settings.RAZORPAY_KEY_ID
    }

@router.post("/first-verify/", auth=JWTAuth())
def verify_first_installment(request, data: PaymentVerifyIn):
    user = request.auth
    payment = get_object_or_404(Payment, razorpay_order_id=data.razorpay_order_id, application__student__user=user)

    services.verify_payment_signature(data.razorpay_order_id, data.razorpay_payment_id, data.razorpay_signature)
    
    services.process_successful_payment(payment, data.razorpay_payment_id)

    return {"message": "Payment verified successfully", "application_status": payment.application.status}


@router.get("/history/", auth=JWTAuth(), response=list[PaymentHistoryOut])
def payment_history(request):
    user = request.auth
    payments = Payment.objects.filter(application__student__user=user)
    return [
        {
            "id": p.id,
            "installment_type": p.installment_type,
            "amount": p.amount,
            "status": p.status,
            "razorpay_payment_id": p.razorpay_payment_id,
            "created_at": p.created_at.isoformat()
        } for p in payments
    ]


# --- Admin Endpoints ---

@router.post("/admin/campaigns/publish/", auth=JWTAuth())
def publish_second_installment(request, data: CampaignPublishIn):
    if request.auth.role != "admin":
        raise HttpError(403, "Only admins can publish campaigns")

    active_campaign = SecondInstallmentCampaign.objects.filter(is_published=True).first()
    if active_campaign:
        raise HttpError(400, "A campaign is already active. Please unpublish it first.")

    campaign = SecondInstallmentCampaign.objects.create(
        title=data.title,
        description=data.description,
        is_published=True,
        published_at=timezone.now(),
        published_by=request.auth
    )
    
    return {"message": "Campaign published successfully", "campaign_id": campaign.id}




import json
import hmac
import hashlib
from django.views.decorators.csrf import csrf_exempt
from django.http import HttpResponse

# ... (keep your existing endpoints above) ...

# --- Webhooks ---

@router.post("/webhook/", auth=None)
@csrf_exempt
def razorpay_webhook(request):
    """
    Razorpay webhook endpoint.
    Razorpay sends a payload with an X-Razorpay-Signature header.
    We MUST verify this signature to ensure the request is truly from Razorpay.
    """
    webhook_secret = settings.RAZORPAY_WEBHOOK_SECRET
    if not webhook_secret:
        return HttpResponse("Webhook secret not configured", status=500)

    # Get signature from headers
    signature = request.headers.get("X-Razorpay-Signature")
    if not signature:
        return HttpResponse("Missing signature", status=400)

    # Verify signature
    body = request.body
    expected_signature = hmac.new(
        webhook_secret.encode(),
        body,
        hashlib.sha256
    ).hexdigest()

    if not hmac.compare_digest(expected_signature, signature):
        return HttpResponse("Invalid signature", status=400)

    # Parse payload
    try:
        payload = json.loads(body)
    except json.JSONDecodeError:
        return HttpResponse("Invalid JSON", status=400)

    event = payload.get("event")
    if event == "payment.captured":
        payment_entity = payload["payload"]["payment"]["entity"]
        order_id = payment_entity["order_id"]
        payment_id = payment_entity["id"]

        # Find our payment record
        from .models import Payment
        payment = Payment.objects.filter(razorpay_order_id=order_id).first()
        
        if payment and payment.status != "completed":
            # Mark as completed (Idempotent: process_successful_payment handles this)
            services.process_successful_payment(payment, payment_id)
            
            # Mark webhook as received
            payment.webhook_received = True
            payment.webhook_processed_at = timezone.now()
            payment.save()

    return HttpResponse("Webhook received", status=200)