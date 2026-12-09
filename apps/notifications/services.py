from django.core.mail import send_mail
from django.conf import settings
from .models import EmailLog, Notification
from .tasks import send_email_task

def create_and_send_email(to_email, to_name, subject, body, template_name, content_object=None):
    """Creates an EmailLog and dispatches a Celery task."""
    log = EmailLog.objects.create(
        to_email=to_email,
        to_name=to_name,
        subject=subject,
        template_name=template_name,
        error_message=body, # Using this field to pass body to Celery
        content_object=content_object
    )
    
    # Send asynchronously via Celery
    send_email_task.delay(log.id)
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