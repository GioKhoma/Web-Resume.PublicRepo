from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.contrib.staticfiles.urls import staticfiles_urlpatterns
from django.urls import include
from django.urls import path, re_path
from django.views import defaults as default_views
from django.views.generic import TemplateView
from web_resume.users.views import (CustomConfirmEmailView, CustomPasswordChangeView
                                    # CustomPasswordResetView, CustomPasswordResetDoneView, CustomPasswordResetConfirmView
                                    )
from allauth.account.views import (
    PasswordResetView, PasswordResetDoneView,
    PasswordResetFromKeyView, PasswordResetFromKeyDoneView,
    # PasswordResetFromKeyInvalidView, 
)


urlpatterns = [
    path("home_page", TemplateView.as_view(template_name="pages/home.html"), name="home"),
    path(
        "about/",
        TemplateView.as_view(template_name="pages/about.html"),
        name="about",
    ),
    # Django Admin, use {% url 'admin:index' %}
    # path(settings.ADMIN_URL, admin.site.urls),
    path("admin/", admin.site.urls),
    # User management
    path("users/", include("web_resume.users.urls", namespace="users")),

    # All Auth Custom Urls
    path("accounts/confirm-email/<key>/", CustomConfirmEmailView.as_view(), name="account_confirm_email"),

    # Password reset
    path('accounts/password/reset/', 
         PasswordResetView.as_view(template_name='users/custom_password_reset.html'), 
         name='account_reset_password'),
    path('accounts/password/reset/done/', 
         PasswordResetDoneView.as_view(template_name='users/custom_password_reset_done.html'), 
         name='account_reset_password_done'),
    # Invalid link page
    path(
        'accounts/password/reset/key/invalid/',
        TemplateView.as_view(template_name='users/custom_reset_from_key_invalid.html'),
        name='account_reset_password_invalid',
    ),
    re_path(
        r'^accounts/password/reset/key/(?P<uidb36>[0-9A-Za-z]+)-(?P<key>.+)/$',
        PasswordResetFromKeyView.as_view(template_name='users/custom_password_reset_confirm.html'),
        name='account_reset_password_from_key',
    ),
    path('accounts/password/reset/key/done/', 
         PasswordResetFromKeyDoneView.as_view(template_name='users/custom_reset_from_key_done.html'), 
         name='account_reset_password_from_key_done'),

    path("accounts/", include("allauth.urls")),
    
    # Your stuff: custom urls includes go here
    path("resume/", include("web_resume.resume_app.urls")),
    path("feed/", include("web_resume.feed_app.urls")),

    path("", include("web_resume.landing_page.urls")),
    # Media files
    *static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT),
]
if settings.DEBUG:
    # Static file serving when using Gunicorn + Uvicorn for local web socket development
    urlpatterns += staticfiles_urlpatterns()


if settings.DEBUG:
    # This allows the error pages to be debugged during development, just visit
    # these url in browser to see how these error pages look like.
    urlpatterns += [
        path(
            "400/",
            default_views.bad_request,
            kwargs={"exception": Exception("Bad Request!")},
        ),
        path(
            "403/",
            default_views.permission_denied,
            kwargs={"exception": Exception("Permission Denied")},
        ),
        path(
            "404/",
            default_views.page_not_found,
            kwargs={"exception": Exception("Page not Found")},
        ),
        path("500/", default_views.server_error),
    ]
    if "debug_toolbar" in settings.INSTALLED_APPS:
        import debug_toolbar

        urlpatterns = [
            path("__debug__/", include(debug_toolbar.urls)),
            *urlpatterns,
        ]
