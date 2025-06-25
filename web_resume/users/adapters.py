from __future__ import annotations

import typing

from allauth.account.adapter import DefaultAccountAdapter
from allauth.socialaccount.adapter import DefaultSocialAccountAdapter
from django.conf import settings
from django.urls import reverse
from django.http import HttpResponseRedirect

from allauth.account.utils import user_email
from allauth.account.models import EmailConfirmation
from allauth.account import app_settings
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.urls import reverse
from django.utils.translation import gettext_lazy as _
from django.conf import settings
from django.contrib.sites.shortcuts import get_current_site
from django.shortcuts import resolve_url
from web_resume.resume_app.models import Profile

from django.core.mail import send_mail
from .models import EmailVerificationCode
import random
from django.utils.http import urlsafe_base64_encode
from django.utils.encoding import force_bytes

if typing.TYPE_CHECKING:
    from allauth.socialaccount.models import SocialLogin
    from django.http import HttpRequest

    from web_resume.users.models import User


class AccountAdapter(DefaultAccountAdapter):
    def is_open_for_signup(self, request: HttpRequest) -> bool:
        return getattr(settings, "ACCOUNT_ALLOW_REGISTRATION", True)
    
    def get_signup_redirect_url(self, request):
        user = request.user
        try:
            profile = user.profile  # assumes OneToOneField from Profile to User
            return resolve_url("users:second_step", profile_uuid=profile.uuid)
        except Profile.DoesNotExist:
            return resolve_url("landing_page:index")  # fallback URL
        
    def get_login_redirect_url(self, request):
        user = request.user
        try:
            profile = user.profile
            return reverse("resume_app:public_resume_view", kwargs={"uuid": profile.uuid})
        except Profile.DoesNotExist:
            return resolve_url("landing_page:index")
    
    # def send_confirmation_mail(self, request, emailconfirmation: EmailConfirmation, signup: bool):
    #     current_site = get_current_site(request)  # Use this function here
    #     activate_url = request.build_absolute_uri(
    #         reverse("account_confirm_email", args=[emailconfirmation.key])
    #     )

    #     user = emailconfirmation.email_address.user

    #     context = {
    #         "user": user,
    #         "email": user.email,
    #         "activate_url": activate_url,
    #         "current_site": current_site,
    #         "site_name": current_site.name,
    #         "expiration_days": 1,
    #         "support_email": getattr(settings, "SUPPORT_EMAIL", "web.resume2025@gmail.com"),
    #     }

    #     subject = "Please confirm your email address"
    #     html_body = render_to_string("users/email/email_confirmation_signup.html", context)

    #     msg = EmailMultiAlternatives(
    #         subject,
    #         body="This email requires an HTML-capable email client.",
    #         from_email=settings.DEFAULT_FROM_EMAIL,
    #         to=[user.email],
    #     )
    #     msg.attach_alternative(html_body, "text/html")
    #     msg.send()

    def send_confirmation_mail(self, request, emailconfirmation, signup):
        user = emailconfirmation.email_address.user

        # Generate and save a 6-digit code
        code = f"{random.randint(100000, 999999)}"
        EmailVerificationCode.objects.create(user=user, code=code)

        uidb64 = urlsafe_base64_encode(force_bytes(user.pk))
        verify_url = request.build_absolute_uri(
            reverse("users:verify_email_code", kwargs={"uidb64": uidb64})
        )

        current_site = get_current_site(request)

        context = {
            "user": user,
            "email": user.email,
            "code": code,
            "verify_url": verify_url,
            "site_name": current_site.name,
            "support_email": getattr(settings, "SUPPORT_EMAIL", "web.resume2025@gmail.com"),
        }

        subject = "Your Email Verification Code"
        html_body = render_to_string("users/email/email_confirmation_code.html", context)

        msg = EmailMultiAlternatives(
            subject=subject,
            body=f"Your verification code is: {code}\nOr visit: {verify_url}",
            from_email=settings.DEFAULT_FROM_EMAIL,
            to=[user.email],
        )
        msg.attach_alternative(html_body, "text/html")
        msg.send()

    def respond_email_verification_sent(self, request, user):
        uidb64 = urlsafe_base64_encode(force_bytes(user.pk))
        verify_url = reverse('users:verify_email_code', kwargs={'uidb64': uidb64})
        return HttpResponseRedirect(verify_url)
    
    # def respond_email_verification_sent(self, request, user):
    #     return HttpResponseRedirect(reverse('users:email_verification_sent'))
    



class SocialAccountAdapter(DefaultSocialAccountAdapter):
    def is_open_for_signup(
        self,
        request: HttpRequest,
        sociallogin: SocialLogin,
    ) -> bool:
        return getattr(settings, "ACCOUNT_ALLOW_REGISTRATION", True)

    def populate_user(
        self,
        request: HttpRequest,
        sociallogin: SocialLogin,
        data: dict[str, typing.Any],
    ) -> User:
        """
        Populates user information from social provider info.

        See: https://docs.allauth.org/en/latest/socialaccount/advanced.html#creating-and-populating-user-instances
        """
        user = super().populate_user(request, sociallogin, data)
        if not user.name:
            if name := data.get("name"):
                user.name = name
            elif first_name := data.get("first_name"):
                user.name = first_name
                if last_name := data.get("last_name"):
                    user.name += f" {last_name}"
        return user
