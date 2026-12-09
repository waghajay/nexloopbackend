from celery import shared_task
from django.core.mail import send_mail
from django.utils import timezone
from django.conf import settings
from .models import EmailLog

@shared_task(bind=True, max_retries=3)
def send_email_task(self, email_log_id):
    try:
        log = EmailLog.objects.get(id=email_log_id)
    except EmailLog.DoesNotExist:
        return

    try:
        send_mail(
            subject=log.subject,
            message=log.error_message, # We'll temporarily store the body in error_message for the task
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[log.to_email],
            fail_silently=False,
        )
        log.status = "sent"
        log.sent_at = timezone.now()
        log.save()
    except Exception as exc:
        log.status = "failed"
        log.error_message = str(exc)
        log.save()
        # Retry with exponential backoff (e.g. 10s, 20s, 40s)
        raise self.retry(exc=exc, countdown=10 * (2 ** self.request.retries))