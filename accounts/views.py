from django.shortcuts import render, redirect
from django.contrib.auth import (
    logout,
    get_user_model,
    update_session_auth_hash
)
from django.contrib.auth.views import LoginView
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.urls import reverse_lazy

from .forms import (
    UserRegistrationForm,
    UserSettingsForm,
    CustomPasswordChangeForm
)
from notifications_app.models import Notification

User = get_user_model()


# ==========================================
# USER REGISTRATION
# ==========================================

def register_view(request):

    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':

        form = UserRegistrationForm(request.POST)

        if form.is_valid():

            user = form.save(commit=False)

            # Automatically assign USER role
            user.role = 'user'

            # Automatically activate new account
            user.is_active = True

            user.save()

            # Notify all active administrators
            admins = User.objects.filter(
                role='admin',
                is_active=True
            )

            for admin in admins:
                Notification.objects.create(
                    recipient=admin,
                    title='New User Registration',
                    message=f'{user.username} has created a new account.',
                    notification_type='user_registered'
                )

            messages.success(
                request,
                'Account created successfully! You can now log in.'
            )

            return redirect('login')

    else:
        form = UserRegistrationForm()

    return render(
        request,
        'accounts/register.html',
        {'form': form}
    )


# ==========================================
# USER LOGIN
# ==========================================

class CustomLoginView(LoginView):

    template_name = 'accounts/login.html'

    redirect_authenticated_user = True

    def get_success_url(self):

        if self.request.user.role == 'admin':
            return reverse_lazy('admin_dashboard')

        return reverse_lazy('user_dashboard')


# ==========================================
# USER LOGOUT
# ==========================================

def logout_view(request):
    logout(request)
    return redirect('login')


# ==========================================
# USER DASHBOARD
# ==========================================

@login_required
def dashboard_view(request):

    return render(
        request,
        'dashboard/index.html'
    )

# ==========================================
# USER ACCOUNT SETTINGS
# ==========================================

@login_required
def settings_view(request):

    if request.method == 'POST':

        form = UserSettingsForm(
            request.POST,
            instance=request.user
        )

        if form.is_valid():
            form.save()

            messages.success(
                request,
                'Your account settings have been updated successfully.'
            )

            return redirect('settings')

    else:

        form = UserSettingsForm(instance=request.user)

    context = {
        'form': form,
        'user_profile': request.user,
    }

    return render(
        request,
        'accounts/settings.html',
        context
    )


    # ==========================================
# CHANGE ACCOUNT PASSWORD
# ==========================================

@login_required
def change_password_view(request):

    if request.method == 'POST':

        form = CustomPasswordChangeForm(
            user=request.user,
            data=request.POST
        )

        if form.is_valid():

            user = form.save()

            # Keep user logged in after password change
            update_session_auth_hash(request, user)

            messages.success(
                request,
                'Your password has been changed successfully.'
            )

            return redirect('settings')

        else:
            messages.error(
                request,
                'Please correct the errors below.'
            )

    else:

        form = CustomPasswordChangeForm(
            user=request.user
        )

    return render(
        request,
        'accounts/change_password.html',
        {'form': form}
    )