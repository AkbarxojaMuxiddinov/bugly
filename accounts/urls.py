from django.urls import path

from . import views

urlpatterns = [
    path("csrf/", views.csrf_token, name="account-csrf"),
    path("password/reset/", views.request_password_reset, name="account-reset-request"),
    path("password/reset/confirm/", views.confirm_password_reset, name="account-reset-confirm"),
    path("register/", views.register, name="account-register"),
    path("login/", views.sign_in, name="account-login"),
    path("logout/", views.sign_out, name="account-logout"),
    path("me/", views.profile, name="account-profile"),
    path("history/", views.history, name="account-history"),
]
