from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.db.models import Q, Count
from suppliers.models import Supplier
from accounts.decorators import admin_required
from django.core.paginator import Paginator
from django.utils.dateparse import parse_date
from django.http import HttpResponse
from django.utils import timezone

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.platypus import (
    SimpleDocTemplate,
    Table,
    TableStyle,
    Paragraph,
    Spacer
)
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
User = get_user_model()


# ==========================================
# USER DASHBOARD
# ==========================================

@login_required
def user_dashboard(request):

    if request.user.role == 'admin':
        return redirect('admin_dashboard')

    # Retrieve only suppliers created by the logged-in user
    user_suppliers = Supplier.objects.filter(
        created_by=request.user
    )

    context = {
        'total_suppliers': user_suppliers.count(),

        'active_suppliers': user_suppliers.filter(
            status='active'
        ).count(),

        'pending_suppliers': user_suppliers.filter(
            status='pending'
        ).count(),

        'inactive_suppliers': user_suppliers.filter(
            status='inactive'
        ).count(),

        'recent_suppliers': user_suppliers.order_by(
            '-created_at'
        )[:5],
    }

    return render(
        request,
        'dashboard/user/index.html',
        context
    )

# ==========================================
# MANAGE USERS
# ==========================================

@admin_required
def manage_users(request):

    users = User.objects.filter(
        role='user'
    ).order_by('-date_joined')

    search_query = request.GET.get('search', '')
    status_filter = request.GET.get('status', 'all')

    # SEARCH USERS
    if search_query:

        users = users.filter(
            Q(username__icontains=search_query) |
            Q(first_name__icontains=search_query) |
            Q(last_name__icontains=search_query) |
            Q(email__icontains=search_query)
        )

    # FILTER ACCOUNTS
    if status_filter == 'active':
        users = users.filter(is_active=True)

    elif status_filter == 'inactive':
        users = users.filter(is_active=False)

    # PAGINATION
    paginator = Paginator(users, 10)

    page_number = request.GET.get('page')

    page_obj = paginator.get_page(page_number)

    context = {
        'users': page_obj,
        'page_obj': page_obj,

        'total_users': User.objects.filter(role='user').count(),

        'active_users': User.objects.filter(
            role='user',
            is_active=True
        ).count(),

        'inactive_users': User.objects.filter(
            role='user',
            is_active=False
        ).count(),

        'search_query': search_query,
        'status_filter': status_filter,
    }

    return render(
        request,
        'dashboard/admin/users.html',
        context
    )

# ==========================================
# ACTIVATE / DEACTIVATE USER
# ==========================================

@admin_required
@require_POST
def toggle_user_status(request, user_id):

    user = get_object_or_404(
        User,
        id=user_id,
        role='user'
    )

    user.is_active = not user.is_active

    user.save(update_fields=['is_active'])

    if user.is_active:

        messages.success(
            request,
            f'{user.username} has been activated successfully.'
        )

    else:

        messages.warning(
            request,
            f'{user.username} has been deactivated.'
        )

    return redirect('manage_users')


# ==========================================
# DELETE USER ACCOUNT
# ==========================================

@admin_required
@require_POST
def delete_user(request, user_id):

    user = get_object_or_404(
        User,
        id=user_id,
        role='user'
    )

    username = user.username

    user.delete()

    messages.success(
        request,
        f'The account belonging to {username} has been deleted.'
    )

    return redirect('manage_users')

# ==========================================
# ADMIN DASHBOARD
# ==========================================

@admin_required
def admin_dashboard(request):

    from django.db.models.functions import TruncMonth

    # ==========================================
    # USER STATISTICS
    # ==========================================

    total_users = User.objects.filter(role='user').count()

    active_users = User.objects.filter(
        role='user',
        is_active=True
    ).count()

    inactive_users = User.objects.filter(
        role='user',
        is_active=False
    ).count()

    # ==========================================
    # SUPPLIER STATISTICS
    # ==========================================

    total_suppliers = Supplier.objects.count()

    active_suppliers = Supplier.objects.filter(
        status='active'
    ).count()

    pending_suppliers = Supplier.objects.filter(
        status='pending'
    ).count()

    inactive_suppliers = Supplier.objects.filter(
        status='inactive'
    ).count()

    # ==========================================
    # SUPPLIER GROWTH
    # ==========================================

    supplier_growth = list(
        Supplier.objects.annotate(
            month=TruncMonth('created_at')
        ).values('month').annotate(
            total=Count('id')
        ).order_by('month')
    )

    supplier_growth_labels = [
        item['month'].strftime('%b %Y')
        for item in supplier_growth
    ]

    supplier_growth_values = [
        item['total']
        for item in supplier_growth
    ]

    # ==========================================
    # SUPPLIER CATEGORY DISTRIBUTION
    # ==========================================

    category_data = list(
        Supplier.objects.values('category').annotate(
            total=Count('id')
        ).order_by('-total')
    )

    category_choices = dict(Supplier.CATEGORY_CHOICES)

    category_labels = [
        category_choices.get(item['category'], item['category'])
        for item in category_data
    ]

    category_values = [
        item['total']
        for item in category_data
    ]

    # ==========================================
    # USER REGISTRATION GROWTH
    # ==========================================

    user_growth = list(
        User.objects.filter(
            role='user'
        ).annotate(
            month=TruncMonth('date_joined')
        ).values('month').annotate(
            total=Count('id')
        ).order_by('month')
    )

    user_growth_labels = [
        item['month'].strftime('%b %Y')
        for item in user_growth
    ]

    user_growth_values = [
        item['total']
        for item in user_growth
    ]

    # ==========================================
    # DASHBOARD CONTEXT
    # ==========================================

    context = {

        'total_users': total_users,
        'active_users': active_users,
        'inactive_users': inactive_users,

        'total_suppliers': total_suppliers,
        'active_suppliers': active_suppliers,
        'pending_suppliers': pending_suppliers,
        'inactive_suppliers': inactive_suppliers,

        'recent_users': User.objects.filter(
            role='user'
        ).order_by('-date_joined')[:5],

        'recent_suppliers': Supplier.objects.select_related(
            'created_by'
        ).order_by('-created_at')[:5],

        'supplier_growth_labels': supplier_growth_labels,
        'supplier_growth_values': supplier_growth_values,

        'category_labels': category_labels,
        'category_values': category_values,

        'user_growth_labels': user_growth_labels,
        'user_growth_values': user_growth_values,
    }

    return render(
        request,
        'dashboard/admin/index.html',
        context
    )
# ==========================================
# REPORTS & ANALYTICS
# ==========================================

def get_report_suppliers(request):

    # ADMIN CAN ACCESS ALL SUPPLIERS
    if request.user.role == 'admin':

        suppliers = Supplier.objects.all()

    # REGULAR USERS CAN ONLY ACCESS THEIR OWN SUPPLIERS
    else:

        suppliers = Supplier.objects.filter(
            created_by=request.user
        )

    start_date = request.GET.get('start_date', '')
    end_date = request.GET.get('end_date', '')

    parsed_start = parse_date(start_date) if start_date else None
    parsed_end = parse_date(end_date) if end_date else None

    if start_date and not parsed_start:
        return None, 'Please enter a valid start date.'

    if end_date and not parsed_end:
        return None, 'Please enter a valid end date.'

    if parsed_start and parsed_end and parsed_start > parsed_end:
        return None, 'Start date cannot be later than end date.'

    if parsed_start:
        suppliers = suppliers.filter(
            created_at__date__gte=parsed_start
        )

    if parsed_end:
        suppliers = suppliers.filter(
            created_at__date__lte=parsed_end
        )

    return suppliers.order_by('-created_at'), None

@login_required
def export_suppliers_pdf(request):

    suppliers, error = get_report_suppliers(request)

    if error:
        messages.error(request, error)
        return redirect('reports_analytics')

    response = HttpResponse(content_type='application/pdf')

    response['Content-Disposition'] = (
        'attachment; filename="supplier_report.pdf"'
    )

    document = SimpleDocTemplate(
        response,
        pagesize=landscape(A4),
        rightMargin=25,
        leftMargin=25,
        topMargin=30,
        bottomMargin=30
    )

    elements = []

    styles = getSampleStyleSheet()

    elements.append(
        Paragraph(
            "SUPPLIER MANAGEMENT SYSTEM",
            styles['Title']
        )
    )

    elements.append(
        Paragraph(
            "Supplier Records Report",
            styles['Heading2']
        )
    )

    elements.append(Spacer(1, 15))

    start_date = request.GET.get('start_date', 'All')
    end_date = request.GET.get('end_date', 'All')

    elements.append(
        Paragraph(
            f"Start Date: {start_date or 'All'}",
            styles['Normal']
        )
    )

    elements.append(
        Paragraph(
            f"End Date: {end_date or 'All'}",
            styles['Normal']
        )
    )

    elements.append(Spacer(1, 15))

    data = [[
        'Company',
        'Contact Person',
        'Email',
        'Phone',
        'Category',
        'Status',
        'Date Added'
    ]]

    for supplier in suppliers:

        data.append([
            supplier.company_name,
            supplier.contact_person,
            supplier.email,
            supplier.phone_number,
            supplier.get_category_display(),
            supplier.get_status_display(),
            supplier.created_at.strftime('%Y-%m-%d')
        ])

    table = Table(
        data,
        repeatRows=1,
        colWidths=[
            110, 90, 125, 75, 85, 65, 80
        ]
    )

    table.setStyle(TableStyle([

        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#312e81')),

        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),

        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),

        ('FONTSIZE', (0, 0), (-1, -1), 8),

        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),

        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),

        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),

        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [
            colors.white,
            colors.HexColor('#f1f5f9')
        ]),

        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),

        ('TOPPADDING', (0, 0), (-1, -1), 8),

    ]))

    elements.append(table)

    elements.append(Spacer(1, 15))

    elements.append(
        Paragraph(
            f"Total Suppliers: {len(data) - 1}",
            styles['Heading3']
        )
    )

    document.build(elements)

    return response

@login_required
def export_suppliers_excel(request):

    suppliers, error = get_report_suppliers(request)

    if error:
        messages.error(request, error)
        return redirect('reports_analytics')

    workbook = Workbook()
    worksheet = workbook.active
    worksheet.title = 'Supplier Records'

    # REPORT TITLE
    worksheet.merge_cells('A1:H1')
    worksheet['A1'] = 'SUPPLIER MANAGEMENT SYSTEM'
    worksheet['A1'].font = Font(
        bold=True,
        size=16,
        color='FFFFFF'
    )
    worksheet['A1'].fill = PatternFill(
        start_color='312E81',
        end_color='312E81',
        fill_type='solid'
    )
    worksheet['A1'].alignment = Alignment(
        horizontal='center'
    )

    worksheet.merge_cells('A2:H2')
    worksheet['A2'] = 'Supplier Records Report'
    worksheet['A2'].font = Font(bold=True, size=12)

    # DATE FILTERS
    worksheet['A4'] = 'Start Date'
    worksheet['B4'] = request.GET.get('start_date') or 'All'

    worksheet['D4'] = 'End Date'
    worksheet['E4'] = request.GET.get('end_date') or 'All'

    # HEADERS
    headers = [
        'Company Name',
        'Contact Person',
        'Email',
        'Phone Number',
        'Address',
        'Category',
        'Status',
        'Date Added'
    ]

    for column, header in enumerate(headers, start=1):

        cell = worksheet.cell(
            row=6,
            column=column,
            value=header
        )

        cell.font = Font(bold=True, color='FFFFFF')

        cell.fill = PatternFill(
            start_color='312E81',
            end_color='312E81',
            fill_type='solid'
        )

        cell.alignment = Alignment(horizontal='center')

    # SUPPLIER RECORDS
    for row, supplier in enumerate(suppliers, start=7):

        values = [
            supplier.company_name,
            supplier.contact_person,
            supplier.email,
            supplier.phone_number,
            supplier.address,
            supplier.get_category_display(),
            supplier.get_status_display(),
            supplier.created_at.strftime('%Y-%m-%d')
        ]

        for column, value in enumerate(values, start=1):
            worksheet.cell(
                row=row,
                column=column,
                value=value
            )

    # COLUMN WIDTHS
    column_widths = {
        'A': 25,
        'B': 22,
        'C': 30,
        'D': 18,
        'E': 35,
        'F': 22,
        'G': 15,
        'H': 18
    }

    for column, width in column_widths.items():
        worksheet.column_dimensions[column].width = width

    # TOTAL SUPPLIERS
    total_row = worksheet.max_row + 2

    worksheet.cell(
        row=total_row,
        column=1,
        value=f'Total Suppliers: {suppliers.count()}'
    ).font = Font(bold=True, size=12)

    # DOWNLOAD
    response = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )

    response['Content-Disposition'] = (
        'attachment; filename="supplier_report.xlsx"'
    )

    workbook.save(response)

    return response

@login_required
def reports_analytics(request):

    # GET ONLY THE SUPPLIERS THE USER IS ALLOWED TO SEE
    suppliers, error = get_report_suppliers(request)

    if error:
        messages.warning(request, error)

        if request.user.role == 'admin':
            return redirect('admin_dashboard')

        return redirect('user_dashboard')

    # CATEGORY STATISTICS
    category_data = list(
        suppliers.values('category').annotate(
            total=Count('id')
        ).order_by('-total')
    )

    category_choices = dict(Supplier.CATEGORY_CHOICES)

    category_labels = [
        category_choices.get(item['category'], item['category'])
        for item in category_data
    ]

    category_values = [
        item['total'] for item in category_data
    ]

    # STATUS STATISTICS
    active_count = suppliers.filter(status='active').count()
    pending_count = suppliers.filter(status='pending').count()
    inactive_count = suppliers.filter(status='inactive').count()

    context = {
        'total_suppliers': suppliers.count(),

        'active_suppliers': active_count,
        'pending_suppliers': pending_count,
        'inactive_suppliers': inactive_count,

        'category_data': category_data,
        'category_labels': category_labels,
        'category_values': category_values,

        'status_values': [
            active_count,
            pending_count,
            inactive_count
        ],

        'recent_suppliers': suppliers.order_by(
            '-created_at'
        )[:10],

        'start_date': request.GET.get('start_date', ''),
        'end_date': request.GET.get('end_date', ''),
    }

    # ADMIN REPORT
    if request.user.role == 'admin':

        context['total_users'] = User.objects.filter(
            role='user'
        ).count()

        template = 'dashboard/admin/reports.html'

    # REGULAR USER REPORT
    else:

        template = 'dashboard/user/reports.html'

    return render(request, template, context)