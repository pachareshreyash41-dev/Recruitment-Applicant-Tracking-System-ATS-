from .services import get_unread_count


def notification_context(request):
    if not request.user.is_authenticated:
        return {
            "unread_notification_count": 0,
        }

    return {
        "unread_notification_count": get_unread_count(request.user),
    }