from django.db import models
import uuid
from django.utils.timezone import now, localtime
from datetime import date
from django.utils import timezone
import datetime
import uuid
from django.contrib.auth import get_user_model
from django.utils.translation import gettext_lazy as _

User = get_user_model()

class BaseModel(models.Model):

    uuid = models.UUIDField(default=uuid.uuid4, editable=False, unique=True,)

    created_at = models.DateTimeField(db_index=True, default=timezone.now) 
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class Profile(BaseModel):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    # email = models.EmailField(unique=True, blank=True, null=True)
    first_name = models.CharField(max_length=100, null=True, blank=True)
    last_name = models.CharField(max_length=100, null=True, blank=True)
    profile_photo = models.ImageField(upload_to='profile_img', null=True, blank=True)
    backgroung_photo = models.ImageField(upload_to='hero_bacground_photos', null=True, blank=True)

    specialization = models.CharField(max_length=100, null=True, blank=True)

    STATUS_CHOICES = (
        ('open_to_work', _('Open to work')),
        ('working_now', _('Currently working')),
        ('not_looking', _('Not looking for work')),
        ('freelancing', _('Freelancing/Contracting')),
        ('student', _('Student')),
        ('retired', _('Retired')),
    )

    status = models.CharField(max_length=100, choices=STATUS_CHOICES, null=True, blank=True)

    twitter = models.URLField(blank=True, null=True)
    facebook = models.URLField(blank=True, null=True)
    instagram = models.URLField(blank=True, null=True)
    linkedin = models.URLField(blank=True, null=True)
    github = models.URLField(blank=True, null=True)

    following = models.ManyToManyField(
        'self',
        symmetrical=False,
        related_name='followers',
        blank=True
    )

    is_demo_profile = models.BooleanField(default=False)

    is_published = models.BooleanField(default=True)
    
    def __str__(self):
        return f"Profile - {self.user.email}"
    
    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}".strip()
    
class Sections(BaseModel):
    profile = models.OneToOneField(Profile, on_delete=models.CASCADE)

    hero = models.BooleanField(default=True)
    about = models.BooleanField(default=True)
    facts = models.BooleanField(default=True)
    skills = models.BooleanField(default=True)
    resume = models.BooleanField(default=True)
    services = models.BooleanField(default=True)
    testimonials = models.BooleanField(default=True)
    contact = models.BooleanField(default=True)

    def __str__(self):
        return "Website Sections Settings"
    
class HeroSection(BaseModel):
    profile = models.ForeignKey(Profile, on_delete=models.CASCADE)
    text = models.CharField(max_length=100, null=True, blank=True)

    def __str__(self):
        return f"Hero: {self.text or 'No text'}"


class AboutSection(BaseModel):
    profile = models.ForeignKey(Profile, on_delete=models.CASCADE)

    header_text = models.TextField(null=True, blank=True)
    header_title = models.CharField(max_length=100, null=True, blank=True)
    content_text = models.TextField(null=True, blank=True)

    website = models.URLField(null=True, blank=True)

    birth_date = models.DateField(blank=True, null=True, default=None)
    age = models.IntegerField(blank=True, null=True)
    degree = models.CharField(max_length=100, blank=True, null=True)
    hobbies = models.CharField(max_length=200, blank=True, null=True)    
    languages = models.CharField(max_length=100, blank=True, null=True)  
    motto = models.CharField(max_length=250, blank=True, null=True)      

    def __str__(self):
        return f"About: {self.profile}"


class FactsSection(BaseModel):
    profile = models.OneToOneField(Profile, on_delete=models.CASCADE)
    about_facts = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"Facts for {self.profile}"


class FactItem(BaseModel):
    profile = models.ForeignKey(Profile, on_delete=models.CASCADE, null=True, blank=True)
    title = models.CharField(max_length=100)
    number = models.IntegerField(default=0)

    def __str__(self):
        return f"{self.title}: {self.number}"

from django.core.validators import MinValueValidator, MaxValueValidator

class SkillsHeader(BaseModel):
    profile = models.ForeignKey(Profile, on_delete=models.CASCADE)
    text = models.TextField(null=True, blank=True)

    def __str__(self):
        return f'skil header text for {self.profile}'

class SkillsSection(BaseModel):
    profile = models.ForeignKey(Profile, on_delete=models.CASCADE)
    name = models.CharField(max_length=100, null=True, blank=True)
    level = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(100)],
        help_text="Skill level from 1 to 100"
    )

    def __str__(self):
        return f"Skill: {self.name or 'Unnamed'} ({self.level}%)"





class ResumeHeaderText(BaseModel):
    profile = models.ForeignKey(Profile, on_delete=models.CASCADE)
    header_text = models.TextField(null=True, blank=True)

    def __str__(self):
        return f"Resume Header Text for {self.profile}"
    
class ResumeHeaderItem(BaseModel):
    profile = models.ForeignKey(Profile, on_delete=models.CASCADE)
    header_text = models.CharField(max_length=100, null=True, blank=True)

    def __str__(self):
        return f"Resume Header Item Text for {self.profile}"
    
class ResumeItems(BaseModel):
    resume_item = models.ForeignKey(ResumeHeaderItem, on_delete=models.CASCADE)
    content_title = models.CharField(max_length=200)

    date_range = models.CharField(max_length=200)

    text = models.TextField(null=True, blank=True)

    def __str__(self):
        return f"Resume Item for {self.resume_item}"


class ServicesHeader(BaseModel):
    profile = models.ForeignKey(Profile, on_delete=models.CASCADE)
    header_text = models.TextField(null=True, blank=True)

    def __str__(self):
        return f"Service header for {self.profile}"
    
class ServicesItem(BaseModel):
    ICON_CHOICES = [
        ('bi bi-briefcase', _('Briefcase')),
        ('bi bi-card-checklist', _('Checklist')),
        ('bi bi-bar-chart', _('Bar Chart')),
        ('bi bi-binoculars', _('Binoculars')),
        ('bi bi-brightness-high', _('Brightness')),
        ('bi bi-calendar4-week', _('Calendar')),
        ('bi bi-people', _('People')),
        ('bi bi-speedometer2', _('Speedometer')),
        ('bi bi-gear', _('Gear')),
        ('bi bi-globe', _('Globe')),
    ]

    profile = models.ForeignKey(Profile, on_delete=models.CASCADE)
    title = models.CharField(max_length=100)
    content = models.TextField()
    icon = models.CharField(max_length=100, choices=ICON_CHOICES, default='bi bi-briefcase')

    def __str__(self):
        return f"services item for {self.profile}"





class TestimonialsHeaderText(BaseModel):
    profile = models.ForeignKey(Profile, on_delete=models.CASCADE)
    text = models.TextField(null=True, blank=True)

    def __str__(self):
        return f"Testimonial header text for {self.profile}"
    
class TestimonialsItem(BaseModel):
    owner_profile = models.ForeignKey(Profile, on_delete=models.CASCADE, related_name='owned_testimonials')
    maker_profile = models.ForeignKey(Profile, on_delete=models.CASCADE, null=True, blank=True, related_name='made_testimonials')

    maker_full_name = models.CharField(max_length=100)
    maker_specialization = models.CharField(max_length=100)
    maker_text = models.TextField()

    visibility = models.BooleanField(default=True)

    def __str__(self):
        return f'Testimonials item for {self.owner_profile}'

class ContactSection(BaseModel):
    profile = models.ForeignKey(Profile, on_delete=models.CASCADE)
    
    location = models.CharField(max_length=100, null=True, blank=True)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=100, null=True, blank=True)

    def __str__(self):
        return f"Contact: {self.profile}"
    

class Notification(BaseModel):
    # Who receives the notification
    receiver = models.ForeignKey(
        Profile, 
        on_delete=models.CASCADE,
        related_name='received_notifications'
    )
    
    # Who created the notification (optional)
    sender = models.ForeignKey(
        Profile,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='created_notifications'
    )

    notification_type = models.CharField(max_length=100, null=True, blank=True)

    testimonial_item = models.OneToOneField(TestimonialsItem, on_delete=models.SET_NULL, blank=True, null=True)
    action_finished = models.BooleanField(default=False)
    
    # Notification content
    title = models.CharField(max_length=100)
    message = models.TextField()
    
    # Status
    is_read = models.BooleanField(default=False)
    
    # Optional action link
    action_url = models.CharField(max_length=200, blank=True, null=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Notification'
        verbose_name_plural = 'Notifications'

    def __str__(self):
        sender_name = self.sender.full_name if self.sender else "System"
        return f"{self.title} to {self.receiver.full_name} from {sender_name} type: {self.notification_type}"

    def mark_as_read(self):
        """Mark notification as read"""
        self.is_read = True
        self.save()