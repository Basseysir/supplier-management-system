from django.contrib import admin
from .models import Supplier


@admin.register(Supplier)
class SupplierAdmin(admin.ModelAdmin):

    list_display = (
        'company_name',
        'contact_person',
        'email',
        'phone_number',
        'category',
        'status',
        'created_at',
    )

    list_filter = (
        'category',
        'status',
        'created_at',
    )

    search_fields = (
        'company_name',
        'contact_person',
        'email',
    )

    list_per_page = 20

    readonly_fields = (
        'created_at',
        'updated_at',
    )