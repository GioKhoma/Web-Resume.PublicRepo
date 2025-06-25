from allauth.account.forms import SignupForm
from allauth.socialaccount.forms import SignupForm as SocialSignupForm
from django.contrib.auth import forms as admin_forms
from django.forms import EmailField
from django.utils.translation import gettext_lazy as _
from django import forms
from .models import User
from web_resume.resume_app.models import Profile


class UserAdminChangeForm(admin_forms.UserChangeForm):
    class Meta(admin_forms.UserChangeForm.Meta):  # type: ignore[name-defined]
        model = User
        field_classes = {"email": EmailField}


class UserAdminCreationForm(admin_forms.AdminUserCreationForm):  # type: ignore[name-defined]  # django-stubs is missing the class, thats why the error is thrown: typeddjango/django-stubs#2555
    """
    Form for User Creation in the Admin Area.
    To change user signup, see UserSignupForm and UserSocialSignupForm.
    """

    class Meta(admin_forms.UserCreationForm.Meta):  # type: ignore[name-defined]
        model = User
        fields = ("email",)
        field_classes = {"email": EmailField}
        error_messages = {
            "email": {"unique": _("This email has already been taken.")},
        }

STATUS_CHOICES = (
    ('open_to_work', 'Open to work'),
    ('working_now', 'Currently working'),
    ('looking', 'Looking for opportunities'),
    ('not_looking', 'Not looking for work'),
    ('freelancing', 'Freelancing/Contracting'),
    ('student', 'Student'),
    ('retired', 'Retired'),
)

from allauth.account.adapter import get_adapter
from allauth.account.models import EmailAddress
from django.forms import ValidationError
from django.contrib.auth import get_user_model

User = get_user_model()

class UserSignupForm(SignupForm):
    """
    Form that will be rendered on a user sign up section/screen.
    Default fields will be added automatically.
    Check UserSocialSignupForm for accounts created from social.
    """

    def clean_email(self):
        email = self.cleaned_data['email']
        # Check if any user with this email exists
        if User.objects.filter(email__iexact=email).exists():
            raise ValidationError("This email is already registered.")

        # Optionally, check in EmailAddress table too (if you use email confirmation)
        if EmailAddress.objects.filter(email__iexact=email).exists():
            raise ValidationError("This email is already registered.")

        return email

    # def save(self, request):
    #     # Ensure you call the parent class's save method
    #     user = super().save(request)
    #     # Any additional user setup here
    #     return user



    # first_name = forms.CharField(
    # max_length=150, 
    # label="First Name", 
    # widget=forms.TextInput(attrs={"placeholder": "Enter your first name"})
    # )

    # last_name = forms.CharField(
    #     max_length=150, 
    #     label="Last Name", 
    #     widget=forms.TextInput(attrs={"placeholder": "Enter your last name"})
    # )

    # specialization = forms.CharField(
    #     max_length=255, 
    #     label="Specialization", 
    #     widget=forms.TextInput(attrs={"placeholder": "Your specialization"})
    # )

    # status = forms.ChoiceField(
    #     choices=STATUS_CHOICES, 
    #     label="Status",
    #     widget=forms.Select(attrs={"placeholder": "Select your status"}) 
    # )

    # def save(self, request):
    #     user = super().save(request)
    #     user.specialization = self.cleaned_data.get('specialization', '')
    #     user.status = self.cleaned_data.get('status', '')
    #     user.save()

    #     # Create profile manually after user has full data
    #     if not user.is_superuser:
    #         Profile.objects.create(
    #             user=user,
    #             first_name=user.first_name,
    #             last_name=user.last_name,
    #             specialization=user.specialization,
    #             status=user.status,
    #         )
    #     return user


class UserSocialSignupForm(SocialSignupForm):
    """
    Renders the form when user has signed up using social accounts.
    Default fields will be added automatically.
    See UserSignupForm otherwise.
    """


from django import forms
from web_resume.resume_app.models import Profile


class UserProfileForm(forms.ModelForm):
    IS_PUBLISHED_CHOICES = (
        (True, _('Visible')),
        (False, _('Hidden')),
    )

    is_published = forms.TypedChoiceField(
        choices=IS_PUBLISHED_CHOICES,
        widget=forms.RadioSelect(attrs={'class': 'inline-radio'}),
        coerce=lambda x: x == 'True',
        required=True,
        label=_('Profile Visibility'),
    )

    class Meta:
        model = Profile
        fields = ['first_name', 'last_name', 'specialization', 'status', 'is_published', 'profile_photo']
        labels = {
            'first_name': _('First Name *'),
            'last_name': _('Last Name *'),
            'specialization': _('Specialization'),
            'status': _('Status'),
            'profile_photo': _('Profile Photo'),
            'is_published': _('Profile Visibility'),
        }
        widgets = {
            'first_name': forms.TextInput(attrs={
                'placeholder': _('First Name'),
            }),
            'last_name': forms.TextInput(attrs={
                'placeholder': _('Last Name'),
            }),
            'specialization': forms.TextInput(attrs={
                'placeholder': _('Your Specialization'),
            }),
            'status': forms.Select(attrs={}),
            'profile_photo': forms.ClearableFileInput(attrs={}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['first_name'].required = True
        self.fields['last_name'].required = True
        self.fields['specialization'].required = False
        self.fields['status'].required = False
        self.fields['profile_photo'].required = False

from .models import EmailVerificationCode

class EmailCodeForm(forms.Form):
    code = forms.CharField(
        max_length=6,
        widget=forms.TextInput(attrs={
            'placeholder': _('Enter code'),
            'class': 'form-control',
        })
    )
