from django.shortcuts import render
from django.http import HttpResponse
from django.contrib.auth import get_user_model
from web_resume.resume_app.models import Profile
from django.utils.translation import (
    activate,
    gettext as _,
)
from django.conf import settings
from django.http import HttpResponseRedirect
from django.contrib import messages
from django.shortcuts import resolve_url
from django.utils.http import url_has_allowed_host_and_scheme

# If the above fails, use this fallback:
LANGUAGE_SESSION_KEY = '_language'  # Manual definition as fallback

def landing_page(request):
    demo_profiles = Profile.objects.filter(is_demo_profile=True)
    
    if request.user.is_authenticated:
        logged_profile = Profile.objects.get(user=request.user)
        context = {
            "logged_profile": logged_profile, 
            "demo_profiles": demo_profiles,
            "tab": "home_page",
        }
    else:
        context = {"demo_profiles": demo_profiles, "tab": "home_page", }
    return render(request, "landing_page/index.html", context)


def set_language(request):
    user_lang = request.POST.get('language')
    next_url = request.POST.get('next', request.META.get('HTTP_REFERER', '/'))

    # Fallback: avoid redirecting back to modal URL
    if "language_switch_modal" in next_url:
        next_url = request.META.get('HTTP_REFERER', '/')

    # Final fallback if even that is not safe
    if not url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()}):
        next_url = resolve_url('/')

    if user_lang in dict(settings.LANGUAGES):
        activate(user_lang)
        request.session[LANGUAGE_SESSION_KEY] = user_lang

        response = HttpResponseRedirect(next_url)
        response.set_cookie(
            settings.LANGUAGE_COOKIE_NAME,
            user_lang,
            max_age=settings.LANGUAGE_COOKIE_AGE,
            path=settings.LANGUAGE_COOKIE_PATH,
            secure=settings.LANGUAGE_COOKIE_SECURE,
            httponly=settings.LANGUAGE_COOKIE_HTTPONLY,
            samesite=settings.LANGUAGE_COOKIE_SAMESITE,
        )

        messages.success(request, _("Language changed to %(language)s") % {
            'language': dict(settings.LANGUAGES)[user_lang]
        })
        return response

    messages.error(request, _("Invalid language selection"))
    return HttpResponseRedirect(next_url)


def generic_page(request):
    return render(request, "landing_page/generic.html")

def elements_page(request):
    return render(request, "landing_page/elements.html")
