from django.shortcuts import redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from functools import wraps


# ==========================================
# ADMIN ACCESS CONTROL
# ==========================================

def admin_required(view_func):

    @wraps(view_func)
    @login_required
    def wrapper(request, *args, **kwargs):

        if request.user.role != 'admin':

            messages.error(
                request,
                'You do not have permission to access this page.'
            )

            return redirect('user_dashboard')

        return view_func(request, *args, **kwargs)

    return wrapper


# ==========================================
# USER ACCESS CONTROL
# ==========================================

def user_required(view_func):

    @wraps(view_func)
    @login_required
    def wrapper(request, *args, **kwargs):

        if request.user.role != 'user':

            messages.error(
                request,
                'You do not have permission to access this page.'
            )

            return redirect('admin_dashboard')

        return view_func(request, *args, **kwargs)

    return wrapper