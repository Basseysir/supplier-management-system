from django.urls import path
from .views import (
    register_view,
    CustomLoginView,
    logout_view,
    settings_view,
    change_password_view
)

urlpatterns = [

    path(
        'register/',
        register_view,
        name='register'
    ),

    path(
        'login/',
        CustomLoginView.as_view(),
        name='login'
    ),

    path(
        'logout/',
        logout_view,
        name='logout'
    ),

    path(
        'settings/',
        settings_view,
        name='settings'
    ),

path('settings/', settings_view, name='settings'),
path('change-password/', change_password_view, name='change_password'),

]