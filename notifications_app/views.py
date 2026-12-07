from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from .models import Notification
# Create your views here.



@login_required
def notification_list(request):

    notifications = Notification.objects.filter(
        recipient=request.user
    )

    context = {
        'notifications': notifications,
        'unread_count': notifications.filter(is_read=False).count(),
    }

    return render(
        request,
        'notifications_app/notification_list.html',
        context
    )


@login_required
@require_POST
def mark_notification_read(request, notification_id):

    notification = get_object_or_404(
        Notification,
        id=notification_id,
        recipient=request.user
    )

    notification.is_read = True
    notification.save()

    return redirect('notification_list')


@login_required
@require_POST
def mark_all_notifications_read(request):

    Notification.objects.filter(
        recipient=request.user,
        is_read=False
    ).update(is_read=True)

    return redirect('notification_list')


@login_required
@require_POST
def delete_notification(request, notification_id):

    notification = get_object_or_404(
        Notification,
        id=notification_id,
        recipient=request.user
    )

    notification.delete()

    return redirect('notification_list')


@login_required
@require_POST
def delete_all_notifications(request):

    Notification.objects.filter(
        recipient=request.user
    ).delete()

    return redirect('notification_list')