from django.urls import path
from . import views

urlpatterns = [
    path('', views.notification_list, name='notification_list'),

    path(
        '<int:notification_id>/read/',
        views.mark_notification_read,
        name='mark_notification_read'
    ),

    path(
        'mark-all-read/',
        views.mark_all_notifications_read,
        name='mark_all_notifications_read'
    ),

    path(
        '<int:notification_id>/delete/',
        views.delete_notification,
        name='delete_notification'
    ),

    path(
        'delete-all/',
        views.delete_all_notifications,
        name='delete_all_notifications'
    ),
]