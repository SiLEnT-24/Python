from django.db.models import Exists, OuterRef, Q

from .models import Notification, NotificationReceipt


def portal_navigation(request):
    user = getattr(request, "portal_user", None)
    if user is None:
        return {"portal_user": None, "portal_unread_count": 0}
    if user.role == "admin":
        audience = Q(audience="admins")
    else:
        audience = Q(audience="students")
    audience |= Q(audience="user", recipient=user)
    read_receipt = NotificationReceipt.objects.filter(
        notification_id=OuterRef("pk"),
        user=user,
    )
    unread_count = (
        Notification.objects.filter(audience)
        .annotate(is_read=Exists(read_receipt))
        .filter(is_read=False)
        .count()
    )
    return {"portal_user": user, "portal_unread_count": unread_count}
