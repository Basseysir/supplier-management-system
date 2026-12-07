from django.contrib import admin
from .models import Notification
# Register your models here.



@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):

    list_display = (
        'title',
        'recipient',
        'notification_type',
        'is_read',
        'created_at',
    )

    list_filter = (
        'notification_type',
        'is_read',
        'created_at',
    )

    search_fields = (
        'title',
        'message',
        'recipient__username',
    )

    list_editable = ('is_read',)