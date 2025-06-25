from celery import shared_task
from django.utils import timezone
from .models import JobVacancy
import logging
from web_resume.resume_app.models import ContactSection
from django.core.mail import send_mail
from django.conf import settings

logger = logging.getLogger(__name__)

@shared_task(bind=True)
def activate_single_vacancy(self, vacancy_id):
    """Task to activate a single vacancy at its publishing_date."""
    try:
        vacancy = JobVacancy.objects.get(id=vacancy_id)
        if not vacancy.is_active and vacancy.planned_publication:
            vacancy.is_active = True
            vacancy.save()

            contact = ContactSection.objects.get(profile=vacancy.profile)
            email = contact.email

            # Send email notification
            send_mail(
                subject="Your vacancy has been published",
                message=f"Hello,\n\nYour job vacancy '{vacancy.title}' has been successfully activated at {timezone.localtime()}.\n\nThank you.",
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[email],
                fail_silently=False,
            )

            logger.info(f"Activated vacancy {vacancy_id} at {timezone.now()}.")
    except JobVacancy.DoesNotExist:
        logger.error(f"Vacancy {vacancy_id} not found.")