from django.urls import path, re_path
from . import views
from .views import user_detail_view
from .views import user_redirect_view
from .views import user_update_view
from django.views.generic import TemplateView

app_name = "users"

urlpatterns = [
    path("~redirect/", view=user_redirect_view, name="redirect"),
    path("~update/", view=user_update_view, name="update"),
    path("<int:pk>/", view=user_detail_view, name="detail"),

    path("auth/", views.custom_auth_view, name="custom_auth"),
    path("auth/email-sent/", TemplateView.as_view(template_name="users/email/email_verification_sent.html"), name="email_verification_sent"),
    path("accounts/confirm-email/<key>/", views.CustomConfirmEmailView.as_view(), name="account_confirm_email"),

    path('password/change/<uuid:uuid>/', views.CustomPasswordChangeView.as_view(), name='account_change_password'),

    path("second_step/<uuid:profile_uuid>/", views.second_step, name="second_step"),

    path("verify-code/<uidb64>/", views.verify_email_code, name="verify_email_code"),
    path("resend-code/<uidb64>/", views.resend_verification_code, name="resend_verification_code"),
]
