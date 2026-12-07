from django.db import models
from django.conf import settings


class Supplier(models.Model):

    CATEGORY_CHOICES = [
        ('technology', 'Technology'),
        ('electronics', 'Electronics'),
        ('food', 'Food & Beverages'),
        ('fashion', 'Fashion'),
        ('construction', 'Construction'),
        ('healthcare', 'Healthcare'),
        ('transportation', 'Transportation'),
        ('professional_services', 'Professional Services'),
        ('other', 'Other'),
    ]

    STATUS_CHOICES = [
        ('active', 'Active'),
        ('inactive', 'Inactive'),
        ('pending', 'Pending'),
    ]

    # Supplier Information

    company_name = models.CharField(max_length=200)

    contact_person = models.CharField(max_length=150)

    email = models.EmailField()

    phone_number = models.CharField(max_length=20)

    address = models.TextField()

    category = models.CharField(
        max_length=50,
        choices=CATEGORY_CHOICES,
        default='other'
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending'
    )

    description = models.TextField(blank=True)

    # Record Keeping

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='suppliers'
    )

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.company_name