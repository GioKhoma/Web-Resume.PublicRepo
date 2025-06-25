from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.messages.views import SuccessMessageMixin
from django.db.models import QuerySet
from django.urls import reverse
from django.utils.translation import gettext_lazy as _
from django.views.generic import DetailView
from django.views.generic import RedirectView
from django.views.generic import UpdateView
from django.shortcuts import render
from web_resume.users.models import User

from allauth.account.forms import LoginForm, ResetPasswordForm
from django.contrib import messages
from allauth.account import app_settings as allauth_settings
from allauth.account.utils import complete_signup
from django.shortcuts import redirect
from allauth.account.views import ConfirmEmailView, PasswordResetView, PasswordResetDoneView, PasswordResetFromKeyView, PasswordChangeView
from .forms import UserSignupForm
from django.http import Http404
from allauth.account.utils import complete_signup
from allauth.account import app_settings as allauth_settings
from django.contrib.auth import login as auth_login
from web_resume.resume_app.models import Profile
from django.http import HttpResponseRedirect
from allauth.account.utils import get_user_model
from allauth.account.utils import user_pk_to_url_str
from django.http import HttpResponse
from django.template.loader import render_to_string
from django.contrib.auth import update_session_auth_hash
from django.contrib.auth import login


class UserDetailView(LoginRequiredMixin, DetailView):
    model = User
    slug_field = "id"
    slug_url_kwarg = "id"


user_detail_view = UserDetailView.as_view()


class UserUpdateView(LoginRequiredMixin, SuccessMessageMixin, UpdateView):
    model = User
    fields = ["name"]
    success_message = _("Information successfully updated")

    def get_success_url(self) -> str:
        assert self.request.user.is_authenticated  # type guard
        return self.request.user.get_absolute_url()

    def get_object(self, queryset: QuerySet | None=None) -> User:
        assert self.request.user.is_authenticated  # type guard
        return self.request.user


user_update_view = UserUpdateView.as_view()


class UserRedirectView(LoginRequiredMixin, RedirectView):
    permanent = False

    def get_redirect_url(self) -> str:
        return reverse("users:detail", kwargs={"pk": self.request.user.pk})


user_redirect_view = UserRedirectView.as_view()

from django.utils.http import urlsafe_base64_encode
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_decode
from django.utils.encoding import force_str

# CUSTOM-------------->

def custom_auth_view(request):
    # Initialize forms properly
    login_form = LoginForm(request=request)  # Note the request=request parameter
    signup_form = UserSignupForm(request=request) if hasattr(UserSignupForm, 'request') else UserSignupForm()

    if request.method == 'POST':
        action = request.POST.get('action')

        if action == 'login':
            login_form = LoginForm(request=request, data=request.POST)
            if login_form.is_valid():
                user = login_form.user

                # Encode user pk as uidb64 for URL
                uidb64 = urlsafe_base64_encode(force_bytes(user.pk))

                # Check if the user's email is verified
                email_address = user.emailaddress_set.filter(email=user.email).first()
                if email_address and not email_address.verified:
                    # Email not verified, reject login
                    # login_form.add_error(None, "Please confirm your email address before logging in.")
                    return redirect("users:verify_email_code", uidb64=uidb64)
                else:
                    profile = Profile.objects.get(user=user)
                    auth_login(request, user, backend='django.contrib.auth.backends.ModelBackend')
                    
                    next_url = request.POST.get('next') or request.GET.get('next')
                    if next_url:
                        return redirect(next_url)
                    return redirect("resume_app:public_resume_view", uuid=profile.uuid)

        elif action == 'signup':
            signup_form = UserSignupForm(request.POST, request=request) if hasattr(UserSignupForm, 'request') else UserSignupForm(request.POST)
            if signup_form.is_valid():
                user = signup_form.save(request)

                # Encode user pk as uidb64 for URL
                uidb64 = urlsafe_base64_encode(force_bytes(user.pk))

                # Build success URL with uidb64
                success_url = reverse('users:verify_email_code', kwargs={'uidb64': uidb64})

                return complete_signup(request, user, allauth_settings.EMAIL_VERIFICATION, success_url=success_url)
                
    return render(request, 'users/webresume_auth.html', {
        'login_form': login_form,
        'signup_form': signup_form
    })

from .models import EmailVerificationCode
from .forms import EmailCodeForm

def verify_email_code(request, uidb64):
    try:
        uid = force_str(urlsafe_base64_decode(uidb64))
        user = User.objects.get(pk=uid)
    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        messages.error(request, "Invalid verification link.")
        return redirect("users:custom_auth")

    if request.method == "POST":
        form = EmailCodeForm(request.POST)
        if form.is_valid():
            code = form.cleaned_data['code']

            # Get latest unused code
            verification = EmailVerificationCode.objects.filter(user=user, is_used=False).order_by('-created_at').first()

            if not verification:
                messages.error(request, "No active verification code found.")
            elif verification.code != code:
                messages.error(request, "Invalid verification code.")
            elif verification.is_expired():
                messages.error(request, "The verification code has expired.")
            else:
                verification.is_used = True
                verification.save()

                email_address = user.emailaddress_set.first()
                if email_address:
                    email_address.verified = True
                    email_address.save()

                auth_login(request, user, backend='django.contrib.auth.backends.ModelBackend')

                messages.success(request, "Email verified successfully.")
                profile = Profile.objects.get(user=user)
                return redirect("users:second_step", profile_uuid=profile.uuid)
    else:
        form = EmailCodeForm()

    return render(request, "users/signup_code_verification.html", {
        "form": form,
        "uidb64": uidb64
    })



from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.utils.http import urlsafe_base64_decode
from django.utils.encoding import force_str
from django.contrib.sites.shortcuts import get_current_site
from django.views.decorators.http import require_POST
from django.urls import reverse

import random

from .models import EmailVerificationCode
from django.contrib.auth import get_user_model

User = get_user_model()

@require_POST
def resend_verification_code(request, uidb64):
    try:
        uid = force_str(urlsafe_base64_decode(uidb64))
        user = User.objects.get(pk=uid)
    except (User.DoesNotExist, ValueError, TypeError, OverflowError):
        messages.error(request, "Invalid user.")
        return redirect("users:custom_auth")

    # Generate new code
    code = f"{random.randint(100000, 999999)}"
    EmailVerificationCode.objects.create(user=user, code=code)

    current_site = get_current_site(request)
    verify_url = request.build_absolute_uri(
        reverse("users:verify_email_code", kwargs={"uidb64": uidb64})
    )

    context = {
        "user": user,
        "email": user.email,
        "code": code,
        "verify_url": verify_url,
        "site_name": current_site.name,
        "support_email": getattr(settings, "SUPPORT_EMAIL", "web.resume2025@gmail.com"),
    }

    subject = "Your New Verification Code"
    html_body = render_to_string("users/email/email_confirmation_code.html", context)

    msg = EmailMultiAlternatives(
        subject=subject,
        body=f"Your new verification code is: {code}",
        from_email=settings.DEFAULT_FROM_EMAIL,
        to=[user.email],
    )
    msg.attach_alternative(html_body, "text/html")
    msg.send()

    messages.success(request, "A new verification code has been sent to your email.")
    return redirect("users:verify_email_code", uidb64=uidb64)




from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from django.core.exceptions import PermissionDenied

class CustomPasswordChangeView(LoginRequiredMixin, PasswordChangeView):
    template_name = 'users/change_password_page.html'
    
    def get_success_url(self):
        uuid = self.kwargs.get("uuid")
        messages.success(self.request, "Your password has been changed successfully.")
        return reverse_lazy("resume_app:public_resume_view", kwargs={"uuid": uuid})

    def form_valid(self, form):
        form.save()  # Save the form first
        # Update the session with the new password hash
        update_session_auth_hash(self.request, form.user)
        return super().form_valid(form)  # Let the parent class handle the redirect

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        profile = getattr(self.request.user, "profile", None)
        context["logged_profile"] = profile
        return context

# from django.contrib.auth.tokens import default_token_generator
# from django.utils.http import urlsafe_base64_decode
# from django.contrib.auth import get_user_model
# from django.shortcuts import redirect
# from allauth.account.views import PasswordResetFromKeyView

# User = get_user_model()

# class CustomPasswordResetFromKeyView(PasswordResetFromKeyView):
#     template_name = 'users/custom_password_reset_confirm.html'
    
#     def dispatch(self, request, uidb36, key, *args, **kwargs):
#         try:
#             # Decode user ID from base36
#             uid = urlsafe_base64_decode(uidb36).decode()
#             user = User.objects.get(pk=uid)
            
#             # Check if token is valid
#             if not default_token_generator.check_token(user, key):
#                 return redirect('account_reset_password_invalid')
                
#             # Store valid token in session for form submission
#             request.session['_password_reset_token'] = key
#             request.session['_password_reset_user_id'] = uid
            
#             return super().dispatch(request, uidb36=uidb36, key=key, *args, **kwargs)
            
#         except (TypeError, ValueError, OverflowError, User.DoesNotExist):
#             return redirect('account_reset_password_invalid')

from django.conf import settings

class CustomConfirmEmailView(ConfirmEmailView):
    def get(self, *args, **kwargs):
        try:
            self.object = self.get_object()
            self.object.confirm(self.request)
            
            user = self.object.email_address.user
            # Manually set the backend before login
            # Choose the first backend that can authenticate this user
            backend_path = settings.AUTHENTICATION_BACKENDS[0]  # or find proper backend dynamically
            user.backend = backend_path

            login(self.request, user)
            
            profile = Profile.objects.get(user=user)
            if not profile.first_name:
                return redirect('users:second_step', profile_uuid=profile.uuid)

            # Default redirect
            return redirect('users:custom_auth')

        except Http404:
            return render(self.request, "users/email/email_verification_failed.html")

from .forms import UserProfileForm

def second_step(request, profile_uuid):
    profile = Profile.objects.get(uuid=profile_uuid)
    if request.method == "POST":
        form = UserProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            return redirect("resume_app:public_resume_view", uuid=profile.uuid)
    
    else:
        template_name = "users/second_step.html"
        form = UserProfileForm(instance=profile)
        context = {"form": form}

    return render(request, template_name, context)

