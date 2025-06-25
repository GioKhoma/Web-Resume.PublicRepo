from django.shortcuts import render, redirect
from web_resume.resume_app.models import Profile
from django.http import HttpResponse
from django.contrib.auth.decorators import login_required
from web_resume.resume_app.services import make_notification_while_follow
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from .forms import ProfileSearchForm
from django.db.models import Q
from django.db.models import Count
from .forms import JobVacancyForm, OrganizationForm
from django.contrib import messages
from django.urls import reverse
from .models import JobVacancy, Organization
from django.utils.translation import gettext_lazy as _



def profiles_feed(request):
    if request.user.is_authenticated:
        logged_profile = Profile.objects.filter(user=request.user).first()
        profile_qs  = Profile.objects.filter(is_published=True).exclude(id=logged_profile.id)
    else:
        logged_profile = None
        profile_qs  = Profile.objects.filter(is_published=True)

    # Handle search filter
    filter_form = ProfileSearchForm(request.GET)
    is_search = request.GET.get("is_search") == "true"
    is_status = request.GET.get("is_status") == "true"
    is_sort = request.GET.get("is_sort") == "true"

    if filter_form.is_valid():
        q = filter_form.cleaned_data.get("q")
        status = filter_form.cleaned_data.get("status")
        sort_by = filter_form.cleaned_data.get("sort_by")

        if q:
            profile_qs = profile_qs.filter(
                Q(first_name__icontains=q) |
                Q(last_name__icontains=q) |
                Q(specialization__icontains=q)
            )
            
        if status:
            profile_qs = profile_qs.filter(status=status)


        profile_qs = profile_qs.annotate(
            testimonial_count=Count('owned_testimonials', filter=Q(owned_testimonials__visibility=True), distinct=True),
            followers_count = Count('followers', distinct=True),
        )
        if sort_by:
            if sort_by == 'followers':
                profile_qs = profile_qs.order_by('-followers_count')  
            elif sort_by == 'created_at':
                profile_qs = profile_qs.order_by('-created_at')
            elif sort_by == 'testimonials':
                profile_qs = profile_qs.order_by('-testimonial_count')

            # Always add a fallback to break ties
            # profile_qs = profile_qs.order_by('-testimonial_count', '-id')
        else:
            profile_qs = profile_qs.order_by('-id')


    per_page = 3
    paginator = Paginator(profile_qs, per_page)  
    page_number = request.GET.get('page')

    try:
        profile_list = paginator.page(page_number)
    except PageNotAnInteger:
        profile_list = paginator.page(1)
    except EmptyPage:
        profile_list = paginator.page(paginator.num_pages)


    current_page = profile_list.number
    total_pages = paginator.num_pages

    if total_pages <= 5:
        page_numbers_to_show = range(1, total_pages + 1)
    else:
        start = max(current_page - 2, 1)
        end = min(current_page + 2, total_pages)
        page_numbers_to_show = range(start, end + 1)

    # Build querystring excluding "page"
    querydict = request.GET.copy()
    querydict.pop('page', None)
    querystring = querydict.urlencode()

    context = {
        "logged_profile": logged_profile,
        "per_page": per_page,
        "page_obj": profile_list,
        "page_numbers_to_show": page_numbers_to_show,
        "filter_form": filter_form,
        "querystring": querystring,
        "tab": "profile_feed",
    }

    htmx = request.headers.get('HX-Request')

    # Check for no results only on search/filter/sort
    if (is_sort or is_status or is_search) and not profile_qs.exists():
        return render(request, "feed_app/no_profiles_found.html")

    # If this is a search request or HTMX pagination request, render partial only
    if is_sort or is_status or is_search or (("page" in request.GET) and htmx):
        return render(request, "feed_app/feed_pagination.html", context)
    
    return render(request, "feed_app/profiles_feed.html", context)


def enable_disable_filter(request, action):
    if action == "enable":
        template_name = "feed_app/filter_container_enable.html"
    elif action == "disable":
        template_name = "feed_app/filter_container_disable.html"

    filter_form = ProfileSearchForm()

    context = {"filter_form": filter_form}

    return render(request, template_name, context)


def manage_followings(request, action, profile_uuid):
    target_profile = Profile.objects.get(uuid=profile_uuid)
    
    if not request.user.is_authenticated:
        template_name = "feed_app/login_alert_modal.html"
        context = {}
    else:
        logged_profile = Profile.objects.get(user=request.user)
        template_name = "feed_app/following_button_obj.html"

        if action == "follow":
            logged_profile.following.add(target_profile)
            logged_profile.save()
            follower_count = target_profile.followers.count()
            make_notification_while_follow(logged_profile, target_profile)

        elif action == "unfollow":
            logged_profile.following.remove(target_profile)
            logged_profile.save()
            follower_count = target_profile.followers.count()

        context = {
            "target_profile": target_profile, 
            "logged_profile": logged_profile,
            "is_following": logged_profile.following.filter(id=target_profile.id).exists(),
            "follower_count": follower_count,
        }

    return render(request, template_name, context)




def vacancies_feed(request):
    if request.user.is_authenticated:
        logged_profile = Profile.objects.get(user=request.user)
    else:
        logged_profile = None
    
    vacancies = JobVacancy.objects.filter(is_active=True)

    template_name = "feed_app/vacancy/vacancy_feed_page.html"

    context = {
        "logged_profile": logged_profile,
        "tab": "vacancies_feed",
        "vacancies": vacancies,
    }
    return render(request, template_name, context)


def vacancy_detail(request, vacancy_uuid):
    htmx = request.headers.get('HX-Request')
    if htmx:
        template_name = "feed_app/vacancy/_vacancy_detail.html"
    else:
        template_name = "feed_app/vacancy/vacancy_detail.html"

    if request.user.is_authenticated:
        logged_profile = Profile.objects.get(user=request.user)
    else:
        logged_profile = None

    vacancy = JobVacancy.objects.get(uuid=vacancy_uuid)

    context = {
        "logged_profile": logged_profile,
        "vacancy": vacancy,
    }

    return render(request, template_name, context)


def company_detail(request, company_uuid):
    htmx = request.headers.get('HX-Request')
    if htmx:
        template_name = "feed_app/company/_company_detail.html"
    else:
        template_name = "feed_app/company/company_detail.html"


    if request.user.is_authenticated:
        logged_profile = Profile.objects.get(user=request.user)
    else:
        logged_profile = None

    company = Organization.objects.get(uuid=company_uuid)

    context = {
        "logged_profile": logged_profile,
        "organization": company,
    }

    return render(request, template_name, context)

from web_resume.feed_app.tasks import activate_single_vacancy
from django.utils import timezone

@login_required
def add_vacancy(request):
    logged_profile = Profile.objects.get(user=request.user)
    action = request.GET.get("action")

    if request.method == "POST":
        job_vacancy_form = JobVacancyForm(request.POST)

        if job_vacancy_form.is_valid():
            job = job_vacancy_form.save(commit=False)
            job.profile = logged_profile
            job.save()

            if action == "save_and_add_other":
                template_name = "feed_app/vacancy/empty_vacancy_form.html"

                job_vacancy_form = JobVacancyForm()
                if job.publishing_date:
                    messages.success(request, _("Scheduled vacancy created successfully. You can now add another one."))
                else:
                    messages.success(request, _("Vacancy posted successfully. You can now add another one."))
                context = {
                    "job_vacancy_form": job_vacancy_form,
                    "logged_profile": logged_profile,
                }

                return render(request, template_name, context)
            else:
                template_name = "feed_app/vacancy/_vacancy_detail.html"
                print("created----------------------------------------------")
                if job.publishing_date:
                    messages.success(request, _("Your vacancy has been scheduled for publishing!"))
                else:
                    messages.success(request, _("Your vacancy has been posted successfully!"))
                context = {   
                    "job_vacancy_form": job_vacancy_form,
                    "logged_profile": logged_profile,
                    "vacancy": job,
                    "creating_vacancy": True,
                }
                if request.headers.get("HX-Request"):
                    # HTMX response with push-url
                    response = render(request, template_name, context)
                    response["HX-Push-Url"] = reverse("feed_app:vacancy_detail", kwargs={"vacancy_uuid": job.uuid})
                    return response

                return render(request, template_name, context)
            
        else:
            print("invalid form", job_vacancy_form.errors)

            # Start with the general message
            combined_message = _("Please correct the errors in the form.")

            # Append relevant custom non-field errors from clean()
            custom_errors = [
                _("Publishing date is required for planned publication."),
                _("Publishing date must be in the future.")
            ]

            matched_errors = [
                str(error) for error in job_vacancy_form.non_field_errors()
                if str(error) in custom_errors
            ]

            if matched_errors:
                combined_message += "\n" + "\n".join(matched_errors)

            messages.error(request, combined_message)

            context = {
                "job_vacancy_form": job_vacancy_form,
                "logged_profile": logged_profile,
            }
            return render(request, "feed_app/vacancy/empty_vacancy_form.html", context)

    elif request.method == "GET":
        if action == "reset_form":
            template_name = "feed_app/vacancy/empty_vacancy_form.html"

            job_vacancy_form = JobVacancyForm()
            messages.success(request, _("The vacancy form has been reset."))
            context = {
                "job_vacancy_form": job_vacancy_form,
                "logged_profile": logged_profile,
            }

            return render(request, template_name, context)
        else:
            job_vacancy_form = JobVacancyForm()

    context = {
        "job_vacancy_form": job_vacancy_form,
        "logged_profile": logged_profile,

    }
    return render(request, "feed_app/vacancy/add_vacancy_page.html", context)


@login_required
def organization_field_visibility(request):
    job_vacancy_form = JobVacancyForm()
    logged_profile = Profile.objects.get(user=request.user)

    action = request.GET.get("action")

    if action == "enable":
        context = {
            "job_vacancy_form": job_vacancy_form, 
            "logged_profile":logged_profile
        }
        return render(request, "feed_app/vacancy/organization_field.html", context)
    elif action == "disable":
        return HttpResponse("")
    else:
        return HttpResponse("Invalid Action")
    
@login_required
def publishing_date_toggle(request):
    job_vacancy_form = JobVacancyForm()

    action = request.GET.get("action")

    if action == "enable":
        return render(request, "feed_app/vacancy/publishing_date_field.html", {"job_vacancy_form": job_vacancy_form})
    elif action == "disable":
        return render(request, "feed_app/vacancy/publishing_date_field_disable.html", {"job_vacancy_form": job_vacancy_form})
    else:
        return HttpResponse("Invalid Action")
    

@login_required
def create_company(request):
    logged_profile = Profile.objects.get(user=request.user)
    job_vacancy_form = JobVacancyForm()  # Used in some templates
    action = request.GET.get("action") or request.POST.get("action")  # Handle both GET/POST

    # --- POST (Form Submission) ---
    if request.method == "POST":
        form = OrganizationForm(request.POST, request.FILES)
        if form.is_valid():
            company = form.save(commit=False)
            company.profile = logged_profile
            company.save()
            
            context = {
                "logged_profile": logged_profile,
                "job_vacancy_form": job_vacancy_form,
                "org": company,
            }

            # Return different templates based on action
            if action == "from_company_feed":
                messages.success(request, _("Organization created successfully!"))
                return render(request, "feed_app/company/company_obj.html", context)
            else:
                messages.success(request, "Organization created successfully!")
                return render(request, "feed_app/vacancy/organization_field.html", context)
        
        else:  # Invalid form
            messages.error(request, _("Please correct the errors below."))
            context = {"form": form}
            if action == "from_company_feed":
                context["from_company_feed"] = True  # Flag to modify form's hx-target/swap
            return render(request, "feed_app/company/add_company_modal.html", context)

    # --- GET (Initial Load/Modal) ---
    else:
        form = OrganizationForm()
        context = {"form": form}
        if action == "from_company_feed":
            context["from_company_feed"] = True  # Flag for modal template
        return render(request, "feed_app/company/add_company_modal.html", context)
    

@login_required
def edit_or_delete_company(request, company_uuid):
    company = Organization.objects.get(uuid=company_uuid)

    if request.method == "POST":
        form = OrganizationForm(request.POST, request.FILES, instance=company)
        if form.is_valid():
            company = form.save()
            messages.success(request, _("Organization updated successfully!"))

            context = {
                # "logged_profile": logged_profile,
                "job_vacancy_form": form,
                "org": company,
            }
            return render(request, "feed_app/company/company_obj.html", context)
        else:  # Invalid form
            messages.error(request, _("Please correct the errors below."))
            context = {
                "form": form,
                "company": company,
                "edit_company": True
            }
            return render(request, "feed_app/company/add_company_modal.html", context)
    elif request.method == "GET":
        form = OrganizationForm(instance=company)

        context = {"form": form, "company": company, "edit_company": True}
        return render(request, "feed_app/company/add_company_modal.html", context)
    
    elif request.method == "DELETE":
        company.delete()
        messages.success(request, _("Organization deleted successfully!"))
        return HttpResponse("")












@login_required
def companies_page(request):
    logged_profile = Profile.objects.get(user=request.user)
    companies = Organization.objects.all()

    context = {
        "logged_profile": logged_profile,
        "companies": companies,
    }

    return render(request, "feed_app/company/company_feed_page.html", context)