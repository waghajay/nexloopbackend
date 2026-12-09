from django.core.mail import send_mail
from django.conf import settings
from django.utils import timezone
from .models import EmailLog, Notification

def create_and_send_email(to_email, to_name, subject, body, template_name, content_object=None):
    """Creates an EmailLog and sends the email synchronously."""
    log = EmailLog.objects.create(
        to_email=to_email,
        to_name=to_name,
        subject=subject,
        template_name=template_name,
        content_object=content_object
    )
    
    try:
        send_mail(
            subject=subject,
            message=body,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[to_email],
            fail_silently=False,
        )
        log.status = "sent"
        log.sent_at = timezone.now()
        log.save()
    except Exception as exc:
        log.status = "failed"
        log.error_message = str(exc)
        log.save()
        # Optional: print to console for debugging
        print(f"Email failed: {exc}")
        
    return log

def create_in_app_notification(user, title, message, notification_type="general", content_object=None):
    """Creates an in-app notification for the student dashboard."""
    return Notification.objects.create(
        user=user,
        title=title,
        message=message,
        notification_type=notification_type,
        content_object=content_object
    )