from django.contrib import admin
from django.urls import path, include
from django.shortcuts import redirect


# HOMEPAGE REDIRECT
def home(request):

    # If the user is not logged in, go to login
    if not request.user.is_authenticated:
        return redirect('login')

    # If the user is an administrator
    if request.user.role == 'admin':
        return redirect('admin_dashboard')

    # If the user is a regular user
    return redirect('user_dashboard')


urlpatterns = [
    path('', home, name='home'),

    path('admin/', admin.site.urls),
    path('accounts/', include('accounts.urls')),
    path('dashboard/', include('dashboard.urls')),
    path('suppliers/', include('suppliers.urls')),
    path('notifications/', include('notifications_app.urls')),
]