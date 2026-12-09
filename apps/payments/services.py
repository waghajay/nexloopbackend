import razorpay
import hmac
import hashlib
from django.conf import settings
from django.utils import timezone
from ninja.errors import HttpError

from .models import Payment
from apps.applications.models import InternshipApplication

def get_razorpay_client():
    return razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))

def create_razorpay_order(amount_in_rupees, receipt_id):
    client = get_razorpay_client()
    amount_in_paise = int(amount_in_rupees * 100)
    
    order_data = {
        "amount": amount_in_paise,
        "currency": "INR",
        "receipt": str(receipt_id),
    }
    return client.order.create(data=order_data)

def verify_payment_signature(razorpay_order_id, razorpay_payment_id, razorpay_signature):
    secret = settings.RAZORPAY_KEY_SECRET.encode()
    msg = f"{razorpay_order_id}|{razorpay_payment_id}".encode()
    generated_signature = hmac.new(secret, msg, hashlib.sha256).hexdigest()
    if not hmac.compare_digest(generated_signature, razorpay_signature):
        raise HttpError(400, "Invalid payment signature")

def process_successful_payment(payment, razorpay_payment_id):
    if payment.status == "completed":
        return

    payment.razorpay_payment_id = razorpay_payment_id
    payment.status = "completed"
    payment.save()

    application = payment.application
    student_user = application.student.user

    # Import notification services
    from apps.notifications.services import create_and_send_email, create_in_app_notification

    if payment.installment_type == "first":
        application.status = "enrolled"
        application.save()
        
        from apps.documents.services import generate_document_for_application
        doc = generate_document_for_application(application, "offer_letter")
        
        # 1. In-App Notification
        create_in_app_notification(
            user=student_user,
            title="First Payment Successful!",
            message="Your payment was received. Your Offer Letter is now ready for download.",
            notification_type="payment",
            content_object=doc
        )
        
        # 2. Email
        create_and_send_email(
            to_email=student_user.email,
            to_name=student_user.first_name,
            subject="NEXLOOP EduTech - Offer Letter Ready",
            body=f"Hello {student_user.first_name},\n\nYour first installment is confirmed. Your Offer Letter (ID: {doc.document_id}) is ready!",
            template_name="payment_confirmed",
            content_object=doc
        )

    elif payment.installment_type == "second":
        application.status = "completed"
        application.save()
        
        from apps.documents.services import generate_document_for_application
        doc = generate_document_for_application(application, "certificate")
        
        create_in_app_notification(
            user=student_user,
            title="Completion Certificate Ready!",
            message="Your final payment is confirmed. Your Completion Certificate is ready for download.",
            notification_type="payment",
            content_object=doc
        )
        
        create_and_send_email(
            to_email=student_user.email,
            to_name=student_user.first_name,
            subject="NEXLOOP EduTech - Completion Certificate Ready",
            body=f"Hello {student_user.first_name},\n\nYour final payment is confirmed. Your Completion Certificate (ID: {doc.document_id}) is ready!",
            template_name="certificate_ready",
            content_object=doc
        )