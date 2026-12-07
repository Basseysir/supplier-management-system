from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth import get_user_model
from django.db.models import Q

from .models import Supplier
from .forms import SupplierForm
from notifications_app.models import Notification

User = get_user_model()


# =====================================
# SUPPLIER ACCESS CONTROL
# =====================================

def get_visible_suppliers(user):
    """
    Administrators can see all suppliers.
    Regular users can only see suppliers they created.
    """

    if user.role == 'admin':
        return Supplier.objects.all()

    return Supplier.objects.filter(created_by=user)


# =====================================
# ALL SUPPLIERS
# =====================================

@login_required
def supplier_list(request):

    suppliers = get_visible_suppliers(request.user)

    search_query = request.GET.get('search', '')
    status_filter = request.GET.get('status', '')

    if search_query:
        suppliers = suppliers.filter(
            Q(company_name__icontains=search_query) |
            Q(contact_person__icontains=search_query) |
            Q(email__icontains=search_query)
        )

    if status_filter:
        suppliers = suppliers.filter(status=status_filter)

    return render(request, 'suppliers/supplier_list.html', {
        'suppliers': suppliers,
        'search_query': search_query,
        'status_filter': status_filter,
    })


# =====================================
# ADD SUPPLIER
# =====================================

@login_required
def add_supplier(request):

    if request.method == 'POST':

        form = SupplierForm(request.POST)

        if form.is_valid():

            supplier = form.save(commit=False)
            supplier.created_by = request.user
            supplier.save()

            # Notify the person who added the supplier
            Notification.objects.create(
                recipient=request.user,
                title='Supplier Added Successfully',
                message=f'You successfully added {supplier.company_name}.',
                notification_type='supplier_added'
            )

            # Notify all active administrators except the person
            # who performed the action
            admins = User.objects.filter(
                role='admin',
                is_active=True
            ).exclude(id=request.user.id)

            for admin in admins:
                Notification.objects.create(
                    recipient=admin,
                    title='New Supplier Added',
                    message=f'{supplier.company_name} was added by {request.user.username}.',
                    notification_type='supplier_added'
                )

            messages.success(
                request,
                'Supplier added successfully!'
            )

            return redirect('supplier_list')

    else:
        form = SupplierForm()

    return render(request, 'suppliers/supplier_form.html', {
        'form': form,
        'title': 'Add New Supplier'
    })


# =====================================
# SUPPLIER DETAILS
# =====================================

@login_required
def supplier_detail(request, supplier_id):

    supplier = get_object_or_404(
        get_visible_suppliers(request.user),
        id=supplier_id
    )

    return render(request, 'suppliers/supplier_detail.html', {
        'supplier': supplier
    })


# =====================================
# EDIT SUPPLIER
# =====================================

@login_required
def edit_supplier(request, supplier_id):

    supplier = get_object_or_404(
        get_visible_suppliers(request.user),
        id=supplier_id
    )

    if request.method == 'POST':

        form = SupplierForm(
            request.POST,
            instance=supplier
        )

        if form.is_valid():

            supplier = form.save()

            # Collect notification recipients without duplicates
            recipient_ids = {request.user.id}

            if supplier.created_by_id:
                recipient_ids.add(supplier.created_by_id)

            admin_ids = User.objects.filter(
                role='admin',
                is_active=True
            ).values_list('id', flat=True)

            recipient_ids.update(admin_ids)

            recipients = User.objects.filter(
                id__in=recipient_ids
            )

            for recipient in recipients:
                Notification.objects.create(
                    recipient=recipient,
                    title='Supplier Updated',
                    message=f'{supplier.company_name} was updated by {request.user.username}.',
                    notification_type='supplier_updated'
                )

            messages.success(
                request,
                'Supplier updated successfully!'
            )

            return redirect('supplier_list')

    else:
        form = SupplierForm(instance=supplier)

    return render(request, 'suppliers/supplier_form.html', {
        'form': form,
        'title': 'Edit Supplier'
    })
# =====================================
# DELETE SUPPLIER
# =====================================

@login_required
def delete_supplier(request, supplier_id):

    supplier = get_object_or_404(
        get_visible_suppliers(request.user),
        id=supplier_id
    )

    if request.method == 'POST':

        supplier_name = supplier.company_name
        owner_id = supplier.created_by_id

        # Collect notification recipients without duplicates
        recipient_ids = {request.user.id}

        if owner_id:
            recipient_ids.add(owner_id)

        admin_ids = User.objects.filter(
            role='admin',
            is_active=True
        ).values_list('id', flat=True)

        recipient_ids.update(admin_ids)

        # Send notifications
        recipients = User.objects.filter(
            id__in=recipient_ids
        )

        for recipient in recipients:
            Notification.objects.create(
                recipient=recipient,
                title='Supplier Deleted',
                message=f'{supplier_name} was deleted by {request.user.username}.',
                notification_type='supplier_deleted'
            )

        supplier.delete()

        messages.success(
            request,
            'Supplier deleted successfully.'
        )

        return redirect('supplier_list')

    return render(request, 'suppliers/supplier_confirm_delete.html', {
        'supplier': supplier
    })