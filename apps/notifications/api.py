from ninja import Router, Schema
from ninja.errors import HttpError
from typing import List
from django.utils import timezone

from apps.core.auth import JWTAuth
from .models import Notification

router = Router(tags=["Notifications"])

class NotificationOut(Schema):
    id: int
    title: str
    message: str
    is_read: bool
    created_at: str

@router.get("/", auth=JWTAuth(), response=List[NotificationOut])
def list_notifications(request):
    notifications = Notification.objects.filter(user=request.auth)
    return [
        {
            "id": n.id,
            "title": n.title,
            "message": n.message,
            "is_read": n.is_read,
            "created_at": n.created_at.isoformat()
        } for n in notifications
    ]

@router.post("/{notification_id}/read/", auth=JWTAuth())
def mark_read(request, notification_id: int):
    try:
        notif = Notification.objects.get(id=notification_id, user=request.auth)
    except Notification.DoesNotExist:
        raise HttpError(404, "Notification not found")
    
    notif.is_read = True
    notif.read_at = timezone.now()
    notif.save()
    return {"message": "Notification marked as read"}