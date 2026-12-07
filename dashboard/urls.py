from django.urls import path
from . import views


urlpatterns = [

    # ADMIN DASHBOARD
    path(
        'admin/',
        views.admin_dashboard,
        name='admin_dashboard'
    ),

    # USER DASHBOARD
    path(
        'user/',
        views.user_dashboard,
        name='user_dashboard'
    ),

    # USER MANAGEMENT
    path(
        'admin/users/',
        views.manage_users,
        name='manage_users'
    ),

    # ACTIVATE / DEACTIVATE
    path(
        'admin/users/<int:user_id>/toggle-status/',
        views.toggle_user_status,
        name='toggle_user_status'
    ),

    # DELETE USER
    path(
        'admin/users/<int:user_id>/delete/',
        views.delete_user,
        name='delete_user'
    ),

    # REPORTS & ANALYTICS
    path(
        'admin/reports/',
        views.reports_analytics,
        name='reports_analytics'
    ),

    # EXPORT SUPPLIERS AS PDF
    path(
        'admin/reports/export/pdf/',
        views.export_suppliers_pdf,
        name='export_suppliers_pdf'
    ),

    # EXPORT SUPPLIERS AS EXCEL
    path(
        'admin/reports/export/excel/',
        views.export_suppliers_excel,
        name='export_suppliers_excel'
    ),

]