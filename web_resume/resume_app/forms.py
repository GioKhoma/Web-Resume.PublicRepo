from django import forms
from .models import (
    Profile, HeroSection, FactsSection, ResumeHeaderText, ServicesHeader,
    FactItem, AboutSection, SkillsHeader, ResumeHeaderItem, TestimonialsHeaderText,
    SkillsSection, Sections, ContactSection, ResumeItems, ServicesItem, TestimonialsItem)

from django.utils.translation import gettext_lazy as _


class ProfileForm(forms.ModelForm):
    delete_photo = forms.BooleanField(
        required=False, 
        label=_("Delete current photo"),
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'})
    )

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
        fields = [
            'first_name', 'last_name', 'specialization', 'status', 'profile_photo', 
            'is_published', 'twitter', 'facebook', 'instagram', 'linkedin', 'github'
        ]

        labels = {
            'first_name': _("First Name"),
            'last_name': _("Last Name"),
            'specialization': _("Specialization"),
            'status': _("Status"),
            'profile_photo': _("Profile Photo"),
            'is_published': _('Profile Visibility'),
            'twitter': "Twitter URL",
            'facebook': "Facebook URL",
            'instagram': "Instagram URL",
            'linkedin': "LinkedIn URL",
            'github': "GitHub URL",
        }

        widgets = {
            'first_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': _('First Name'),
            }),
            'last_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': _('Last Name'),
            }),
            'specialization': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': _('Enter Your Specialization'),
            }),
            'status': forms.Select(attrs={
                'class': 'form-control',
                'placeholder': _('Select your current status'),
            }),
            'profile_photo': forms.ClearableFileInput(attrs={
                'class': 'form-control',
                'accept': 'image/*',
            }),
            'twitter': forms.URLInput(attrs={
                'class': 'form-control',
                'placeholder': 'Twitter URL',
            }),
            'facebook': forms.URLInput(attrs={
                'class': 'form-control',
                'placeholder': 'Facebook URL',
            }),
            'instagram': forms.URLInput(attrs={
                'class': 'form-control',
                'placeholder': 'Instagram URL',
            }),
            'linkedin': forms.URLInput(attrs={
                'class': 'form-control',
                'placeholder': 'LinkedIn URL',
            }),
            'github': forms.URLInput(attrs={
                'class': 'form-control',
                'placeholder': 'GitHub URL',
            }),
        }

    def save(self, commit=True):
        profile = super().save(commit=False)

        # If delete_photo checkbox is checked, remove image
        if self.cleaned_data.get('delete_photo') and profile.profile_photo:
            profile.profile_photo.delete(save=False)
            profile.profile_photo = None

        if commit:
            profile.save()

        return profile
    
class SectionsForm(forms.ModelForm):
    class Meta:
        model = Sections
        fields = [
            'hero',
            'about',
            'facts',
            'testimonials',
            'skills',
            'resume',
            'services',
            # 'contact',
        ]

        labels = {
            'hero': _("Hero Section"),
            'about': _("About Section"),
            'facts': _("Facts Section"),
            'testimonials': _("Testimonials Section"),
            'skills': _("Skills Section"),
            'resume': _("Resume Section"),
            'services': _("Services Section"),
            # 'contact': _("Contact Section"),
        }

        widgets = {
            field: forms.CheckboxInput(attrs={'class': 'form-check-input'})
            for field in fields
        }
    
class ProfileBackgroundPhotoForm(forms.ModelForm):
    delete_background = forms.BooleanField(
        required=False,
        label="Delete current background photo",
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'})
    )

    class Meta:
        model = Profile
        fields = ['backgroung_photo']

        widgets = {
            'backgroung_photo': forms.ClearableFileInput(attrs={
                'class': 'form-control',
                'accept': 'image/*',
            }),
        }

        labels = {
            'backgroung_photo': 'Upload Background Photo',
        }

    def save(self, commit=True):
        profile = super().save(commit=False)

        # Delete existing photo if checkbox is checked
        if self.cleaned_data.get('delete_background') and profile.backgroung_photo:
            profile.backgroung_photo.delete(save=False)
            profile.backgroung_photo = None

        if commit:
            profile.save()

        return profile

class HeroSectionForm(forms.ModelForm):
    class Meta:
        model = HeroSection
        fields = ['text']  # Only include editable field(s)

        widgets = {
            'text': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter hero section text...'
            }),
        }

        labels = {
            'text': 'Hero Text',
        }

class FactsSectionForm(forms.ModelForm):
    class Meta:
        model = FactsSection
        fields = ['about_facts']
        widgets = {
            'about_facts': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': _('Write a description about your facts...')
            }),
        }
        labels = {
            'about_facts': _('Facts Section Description')
        }

class FactItemForm(forms.ModelForm):
    class Meta:
        model = FactItem
        fields = ['title', 'number']
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': _('e.g. Happy Clients')
            }),
            'number': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': _('e.g. 100')
            }),
        }
        labels = {
            'title': _('Fact Title'),
            'number': _('Fact Number')
        }


class AboutSectionForm(forms.ModelForm):
    class Meta:
        model = AboutSection
        fields = [
            'header_text',
            'header_title',
            'content_text',
            'birth_date',
            'age',
            'degree',
            'hobbies',
            'languages',
            'motto',
        ]
        widgets = {
            'birth_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'age': forms.NumberInput(attrs={'class': 'form-control'}),
            'degree': forms.TextInput(attrs={'class': 'form-control'}),
            'hobbies': forms.TextInput(attrs={'class': 'form-control'}),
            'languages': forms.TextInput(attrs={'class': 'form-control'}),
            'motto': forms.TextInput(attrs={'class': 'form-control'}),
            'header_text': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'header_title': forms.TextInput(attrs={'class': 'form-control'}),
            'content_text': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
        }




class SkillsHeaderForm(forms.ModelForm):
    class Meta:
        model = SkillsHeader
        fields = ['text']
        widgets = {
            'text': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': _('Enter a description or header for your skills section'),
                'rows': 4
            })
        }
        labels = {
            'text': _('Skills Header Text'),
        }


class SkillsSectionForm(forms.ModelForm):
    class Meta:
        model = SkillsSection
        fields = ['name', 'level']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': _('Skill name (e.g., Python)')
            }),
            'level': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': _('Skill level (1–100)'),
                'min': 1,
                'max': 100
            })
        }
        labels = {
            'name': _('Skill Name'),
            'level': _('Skill Level')
        }

class ContactForm(forms.Form):
    name = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            # 'placeholder': 'Your Name',
            'id': 'name',
        })
    )
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            # 'placeholder': 'Your Email',
            'id': 'email',
        })
    )
    subject = forms.CharField(
        max_length=150,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            # 'placeholder': 'Subject',
            'id': 'subject',
        })
    )
    message = forms.CharField(
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            # 'placeholder': 'Message',
            'rows': 10,
            'id': 'message',
        })
    )

class ContactSectionForm(forms.ModelForm):
    class Meta:
        model = ContactSection
        fields = ['location', 'email', 'phone']
        widgets = {
            'location': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter your location'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Enter your email'}),
            'phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter your phone number'}),
        }

class ResumeHeaderTextForm(forms.ModelForm):
    class Meta:
        model = ResumeHeaderText
        fields = ['header_text']
        widgets = {
            'header_text': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }
        labels = {
            'header_text': _('Resume Section Header'),
        }

class ResumeHeaderItemForm(forms.ModelForm):
    class Meta:
        model = ResumeHeaderItem
        fields = ['header_text']
        widgets = {
            'header_text': forms.TextInput(attrs={'class': 'form-control'}),
        }
        labels = {
            'header_text': _('Section Title'),
        }

class ResumeItemsForm(forms.ModelForm):
    class Meta:
        model = ResumeItems
        fields = ['content_title', 'date_range', 'text']
        widgets = {
            'content_title': forms.TextInput(attrs={'class': 'form-control'}),
            'date_range': forms.TextInput(attrs={'class': 'form-control'}),
            'text': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
        }
        labels = {
            'content_title': _('Title'),
            'date_range': _('Date Range'),
            'text': _('Description'),
        }


class ServicesHeaderForm(forms.ModelForm):
    class Meta:
        model = ServicesHeader
        fields = ['header_text']
        widgets = {
            'header_text': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }

class ServicesItemForm(forms.ModelForm):
    class Meta:
        model = ServicesItem
        fields = ['title', 'content', 'icon']
        labels = {
            'title': _('Title'),
            'content': _('Content'),
            'icon': _('Icon'),
        }
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'content': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'icon': forms.Select(attrs={'class': 'form-select'}),
        }



class TestimonialsHeaderTextForm(forms.ModelForm):
    class Meta:
        model = TestimonialsHeaderText
        fields = ['text']  
        widgets = {
            'text': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Enter testimonial header text'}),
        }


class TestimonialsItemForm(forms.ModelForm):
    class Meta:
        model = TestimonialsItem
        fields = ['maker_full_name', 'maker_specialization', 'maker_text']
        widgets = {
            'maker_full_name': forms.TextInput(attrs={
                'class': 'form-control',
                # 'placeholder': 'Your Full Name'
            }),
            'maker_specialization': forms.TextInput(attrs={
                'class': 'form-control',
                # 'placeholder': 'Your Specialization'
            }),
            'maker_text': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                # 'placeholder': 'Testimonial Text'
            }),
        }

