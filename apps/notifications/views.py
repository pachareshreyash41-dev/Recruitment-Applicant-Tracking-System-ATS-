from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from .forms import NotificationFilterForm
from .models import Notification
from .services import (
    filter_notifications,
    mark_all_as_read,
    mark_notification_as_read,
)


@login_required
def notification_list_view(request):
    form = NotificationFilterForm(request.GET or None)

    notification_type = ""
    status = ""

    if form.is_valid():
        notification_type = form.cleaned_data.get("notification_type")
        status = form.cleaned_data.get("status")

    notifications = filter_notifications(
        user=request.user,
        notification_type=notification_type,
        status=status,
    )

    paginator = Paginator(notifications, 20)
    page_obj = paginator.get_page(request.GET.get("page"))

    return render(
        request,
        "notifications/notification_list.html",
        {
            "form": form,
            "page_obj": page_obj,
            "notifications": page_obj.object_list,
        },
    )


@login_required
def notification_detail_view(request, pk):
    notification = get_object_or_404(
        Notification,
        pk=pk,
        recipient=request.user,
    )

    if not notification.is_read:
        notification.mark_as_read()

    return render(
        request,
        "notifications/notification_detail.html",
        {"notification": notification},
    )


@login_required
@require_POST
def notification_mark_read_view(request, pk):
    notification = mark_notification_as_read(request.user, pk)

    if notification is None:
        messages.error(request, "Notification not found.")
        return redirect("notifications:list")

    messages.success(request, "Notification marked as read.")

    if notification.target_url and url_has_allowed_host_and_scheme(
        notification.target_url, allowed_hosts={request.get_host()}
    ):
        return redirect(notification.target_url)

    return redirect("notifications:list")


@login_required
@require_POST
def notification_mark_all_read_view(request):
    count = mark_all_as_read(request.user)

    messages.success(
        request,
        f"{count} notification(s) marked as read.",
    )

    return redirect("notifications:list")


@login_required
@require_POST
def notification_delete_view(request, pk):
    notification = get_object_or_404(
        Notification,
        pk=pk,
        recipient=request.user,
    )

    notification.delete()

    messages.success(request, "Notification deleted.")
    return redirect("notifications:list")