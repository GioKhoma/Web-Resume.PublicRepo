from django import forms
from web_resume.resume_app.models import Profile
from django.urls import reverse_lazy
from django.utils.translation import gettext_lazy as _
from django.utils import timezone
from .models import JobVacancy

class ProfileSearchForm(forms.Form):
    q = forms.CharField(
        required=False,
        label='',
        widget=forms.TextInput(attrs={
            'placeholder': _('Search by name or specialization...'),
            'class': 'input',
            'name': 'q',
            'hx-get': reverse_lazy('feed_app:profiles_feed'),
            'hx-target': '#feed_with_pagination',
            'hx-trigger': 'keyup changed delay:300ms',
            'hx-vals': '{"is_search": "true"}',
            'hx-include': '#profile-filter-form'
        })
    )

    status = forms.ChoiceField(
        required=False,
        choices=[('', '------')] + [(key, _(value)) for key, value in Profile.STATUS_CHOICES],
        widget=forms.Select(attrs={
            'class': 'select',
            'name': 'status',
            'hx-get': reverse_lazy('feed_app:profiles_feed'),
            'hx-trigger': 'change',
            'hx-target': '#feed_with_pagination',
            'hx-vals': '{"is_status": "true"}',
            'hx-include': '#profile-filter-form',
        })
    )

    sort_by = forms.ChoiceField(
        required=False,
        choices=[
            ('', '------'),
            ('created_at', _('Created Time')),
            ('followers', _('Follower Count')),
            ('testimonials', _('Testimonials Count')),
        ],
        widget=forms.Select(attrs={
            'class': 'select',
            'hx-get': reverse_lazy('feed_app:profiles_feed'),
            'hx-trigger': 'change',
            'hx-target': '#feed_with_pagination',
            'hx-vals': '{"is_sort": "true"}',
            'hx-include': '#profile-filter-form',
        })
    )


from django import forms
from django.utils import timezone
from django.utils.translation import gettext_lazy as _
from .models import JobVacancy, Organization

class NoColonForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.label_suffix = ''

class JobVacancyForm(NoColonForm):
    class Meta:
        model = JobVacancy
        fields = [
            'organization',
            'title',
            'description',
            'category',
            'location',
            'deadline',
            'salary',
            'work_arrangement',
            'job_type',
            'planned_publication',
            'publishing_date',
        ]
        labels = {
            'organization': _("Company / Organization owned by my profile"),
            'title': _("Job Title *"),
            'description': _("Job Description *"),
            'category': _("Job Category *"),
            'location': _("Location"),
            'deadline': _("Application Deadline *"),
            'salary': _("Salary"),
            'work_arrangement': _("Work Arrangement *"),
            'job_type': _("Job Type *"),
            'planned_publication': _("Schedule Publication"),
            'publishing_date': _("Planned Publishing Date"),
        }
        widgets = {
            'title': forms.TextInput(attrs={
                'placeholder': _('Job Title'),
                'class': 'form-control',
            }),
            'salary': forms.TextInput(attrs={
                'placeholder': _('Salary'),
                'class': 'form-control'
            }),
            'description': forms.Textarea(attrs={
                'placeholder': _('Detailed job description, requirements, benefits...'),
                'class': 'form-control',
                'rows': 6
            }),
            'organization': forms.Select(attrs={
                'class': 'form-select'
            }),
            'category': forms.Select(attrs={
                'class': 'form-select'
            }),
            'work_arrangement': forms.Select(attrs={
                'class': 'form-select'
            }),
            'job_type': forms.Select(attrs={
                'class': 'form-select'
            }),
            'location': forms.Select(attrs={
                'class': 'form-select'
            }),
            'deadline': forms.DateInput(attrs={
                'type': 'date',
                'class': 'form-control',
                'min': timezone.now().date().isoformat()
            }),
            'publishing_date': forms.DateTimeInput(attrs={
                'type': 'datetime-local',
                'class': 'form-control'
            }),
            'planned_publication': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            }),
        }


class OrganizationForm(NoColonForm):
    class Meta:
        model = Organization
        fields = ['name', 'description', 'website', 'logo']
        labels = {
            'name': _('Name *'),
            'description': _('Description *'),
            'website': _('Website'),
            'logo': _('Logo'),
        }
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': _('Organization name')}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': _('Organization description')}),
            'website': forms.URLInput(attrs={'class': 'form-control', 'placeholder': 'https://example.com'}),
            'logo': forms.ClearableFileInput(attrs={'class': 'form-control-file'}),
        }




# Filtering
from .models import JobVacancy, CATEGORY_CHOICES, GEORGIAN_CITIES, JOB_TYPE_CHOICES, WORK_ARRANGEMENT_CHOICES

class JobVacancyFilterForm(forms.Form):
    q = forms.CharField(
        required=False,
        label='',
        widget=forms.TextInput(attrs={
            'placeholder': _('Search by title, organization, or profile'),
            'class': 'input',
            'name': 'q',
            'hx-get': reverse_lazy('feed_app:vacancies_feed'),
            'hx-target': '#vacancy_feed_with_pagination',
            'hx-trigger': 'keyup changed delay:300ms',
            'hx-include': '#vacancy-filter-form',
            'hx-vals': '{"is_search": "true"}',
        })
    )

    category = forms.ChoiceField(
        required=False,
        choices=[('', _('All Categories'))] + list(CATEGORY_CHOICES),
        widget=forms.Select(attrs={
            'class': 'select',
            'name': 'category',
            'hx-get': reverse_lazy('feed_app:vacancies_feed'),
            'hx-trigger': 'change',
            'hx-target': '#vacancy_feed_with_pagination',
            'hx-include': '#vacancy-filter-form',
            'hx-vals': '{"is_category": "true"}',
        })
    )

    location = forms.ChoiceField(
        required=False,
        choices=[('', _('All Locations'))] + list(GEORGIAN_CITIES),
        widget=forms.Select(attrs={
            'class': 'select',
            'name': 'location',
            'hx-get': reverse_lazy('feed_app:vacancies_feed'),
            'hx-trigger': 'change',
            'hx-target': '#vacancy_feed_with_pagination',
            'hx-include': '#vacancy-filter-form',
            'hx-vals': '{"is_location": "true"}',
        })
    )

    job_type = forms.ChoiceField(
        required=False,
        choices=[('', _('All Job Types'))] + list(JOB_TYPE_CHOICES),
        widget=forms.Select(attrs={
            'class': 'select',
            'name': 'job_type',
            'hx-get': reverse_lazy('feed_app:vacancies_feed'),
            'hx-trigger': 'change',
            'hx-target': '#vacancy_feed_with_pagination',
            'hx-include': '#vacancy-filter-form',
            'hx-vals': '{"is_job_type": "true"}',
        })
    )

    work_arrangement = forms.ChoiceField(
        required=False,
        choices=[('', _('All Work Arrangements'))] + list(WORK_ARRANGEMENT_CHOICES),
        widget=forms.Select(attrs={
            'class': 'select',
            'name': 'work_arrangement',
            'hx-get': reverse_lazy('feed_app:vacancies_feed'),
            'hx-trigger': 'change',
            'hx-target': '#vacancy_feed_with_pagination',
            'hx-include': '#vacancy-filter-form',
            'hx-vals': '{"is_work_arrangement": "true"}',
        })
    )


