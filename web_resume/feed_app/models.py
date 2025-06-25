from django.db import models
import uuid
from django.utils.timezone import now, localtime
from datetime import date
from django.utils import timezone
import datetime
import uuid
from django.utils.translation import gettext_lazy as _
from web_resume.resume_app.models import Profile
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError

User = get_user_model()

class BaseModel(models.Model):

    uuid = models.UUIDField(default=uuid.uuid4, editable=False, unique=True,)

    created_at = models.DateTimeField(db_index=True, default=timezone.now) 
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class Organization(BaseModel):
    profile = models.ForeignKey(Profile, on_delete=models.CASCADE)
    name = models.CharField(max_length=255)
    description = models.TextField()
    website = models.URLField(blank=True, null=True)
    logo = models.ImageField(upload_to='org_logos/', blank=True, null=True)

    def __str__(self):
        return f"Organization - {self.name}"
    

# class Country(models.Model):
#     name = models.CharField(max_length=100)
#     code = models.CharField(max_length=3)  # ISO code (optional)

#     def __str__(self):
#         return self.name

# class City(models.Model):
#     name = models.CharField(max_length=100)
#     country = models.ForeignKey(Country, on_delete=models.CASCADE)

#     def __str__(self):
#         return f"{self.name}, {self.country.name}"
    
# class Category(BaseModel):
#     name = models.CharField(max_length=100, blank=True, null=True)
#     slug = models.SlugField(unique=True, blank=True, null=True)

#     def __str__(self):
#         return self.name
    
#     def translated_name(self):
#         return _(self.name)
WORK_ARRANGEMENT_CHOICES = (
    ('onsite', _('On-site')),
    ('remote', _('Remote')),
    ('hybrid', _('Hybrid')),
    ('flexible', _('Flexible')),
)

JOB_TYPE_CHOICES = (
    ('full-time', _('Full-time')),
    ('part-time', _('Part-time')),
    ('contract', _('Contract')),
    ('internship', _('Internship')),
    ('temporary', _('Temporary')),
    ('freelance', _('Freelance')),
)

GEORGIAN_CITIES = (
    ('tbilisi', _('Tbilisi, Sakartvelo')),
    ('kutaisi', _('Kutaisi, Sakartvelo')),
    ('batumi', _('Batumi, Sakartvelo')),
    ('rustavi', _('Rustavi, Sakartvelo')),
    ('gori', _('Gori, Sakartvelo')),
    ('zugdidi', _('Zugdidi, Sakartvelo')),
    ('poti', _('Poti, Sakartvelo')),
    ('telavi', _('Telavi, Sakartvelo')),
    ('akhaltsikhe', _('Akhaltsikhe, Sakartvelo')),
    ('ozurgeti', _('Ozurgeti, Sakartvelo')),
    ('borjomi', _('Borjomi, Sakartvelo')),
    ('marneuli', _('Marneuli, Sakartvelo')),
    ('sighnaghi', _('Sighnaghi, Sakartvelo')),
    ('akhalkalaki', _('Akhalkalaki, Sakartvelo')),
    ('tetritskaro', _('Tetritskaro, Sakartvelo')),
    ('lagodekhi', _('Lagodekhi, Sakartvelo')),
    ('ambrolauri', _('Ambrolauri, Sakartvelo')),
    ('sachkhere', _('Sachkhere, Sakartvelo')),
    ('dusheti', _('Dusheti, Sakartvelo')),
    ('tsalenjikha', _('Tsalenjikha, Sakartvelo')),
)

CATEGORY_CHOICES = (
    ('other', _('Other')),
    ('food_service', _('Food Service')),
    ('beauty_fashion', _('Beauty / Fashion')),
    ('medicine_pharmacy', _('Medicine / Pharmacy')),
    ('law', _('Law')),
    ('education', _('Education')),
    ('media_publishing', _('Media / Publishing')),
    ('it_programming', _('IT / Programming')),
    ('security_safety', _('Security / Safety')),
    ('cleaning', _('Cleaning')),
    ('construction_renovation', _('Construction / Renovation')),
    ('logistics_transport_distribution', _('Logistics / Transport / Distribution')),
    ('technical_staff', _('General Technical Staff')),
    ('pr_marketing', _('PR / Marketing')),
    ('sales', _('Sales')),
    ('finance_statistics', _('Finance / Statistics')),
    ('administration_management', _('Administration / Management')),
)
    
class JobVacancy(BaseModel):
    # If vacancy is posted by 1 person
    profile = models.ForeignKey(Profile, on_delete=models.CASCADE, related_name="profile_vacancies", blank=True, null=True)

    # If vacancy is posted by Organization
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name='organization_vacancies', blank=True, null=True)

    title = models.CharField(max_length=255)
    description = models.TextField()
    salary = models.CharField(max_length=100, blank=True, null=True)
    work_arrangement = models.CharField(
        max_length=20,
        choices=WORK_ARRANGEMENT_CHOICES,
    )
    job_type = models.CharField(
        max_length=20,
        choices=JOB_TYPE_CHOICES,
    )
    category = models.CharField(max_length=255, choices=CATEGORY_CHOICES)
    # category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True)
    # city = models.ForeignKey(City, on_delete=models.SET_NULL, null=True, blank=True)
    location = models.CharField(max_length=255, choices=GEORGIAN_CITIES, null=True, blank=True)
    deadline = models.DateField()
    
    planned_publication = models.BooleanField(default=False)
    publishing_date = models.DateTimeField(null=True, blank=True)
    is_active = models.BooleanField(default=True)

    def clean(self):
        """Validate publishing_date if planned_publication is True."""
        if self.planned_publication and not self.publishing_date:
            raise ValidationError("Publishing date is required for planned publication.")
        if self.planned_publication and self.publishing_date <= timezone.now():
            raise ValidationError("Publishing date must be in the future.")

    # Uncomment this when have better CPU and RAM on digital ocean, becuase with celery worker and flower droplet can't handle it

    def save(self, *args, **kwargs):
        """Ensure object has an ID before scheduling task."""
        is_new = self.pk is None
        super().save(*args, **kwargs)  # save first so self.id is populated

        # Only schedule if publishing_date is in the future
        if self.planned_publication and self.publishing_date:
            if self.publishing_date > timezone.now():
                self.is_active = False
                super().save(update_fields=["is_active"])  # update status only

                from .tasks import activate_single_vacancy
                activate_single_vacancy.apply_async(
                    args=[self.id],
                    eta=self.publishing_date,
                    task_id=f"activate_vacancy_{self.id}"
                )
            else:
                self.is_active = True
                super().save(update_fields=["is_active"])

    def __str__(self):
        return f"{self.title}"
    
    
