from django.db import models
from django.conf import settings
# Create your models here.


class Notification(models.Model):

    NOTIFICATION_TYPES = [
        ('user_registered', 'New User Registration'),
        ('supplier_added', 'New Supplier Added'),
        ('supplier_updated', 'Supplier Updated'),
        ('supplier_deleted', 'Supplier Deleted'),
        ('general', 'General Notification'),
    ]

    recipient = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='notifications'
    )

    title = models.CharField(max_length=200)

    message = models.TextField()

    notification_type = models.CharField(
        max_length=50,
        choices=NOTIFICATION_TYPES,
        default='general'
    )

    is_read = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title