from django.db.models.signals import post_save
from django.dispatch import receiver
from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.mail import send_mail
from .models import (
    Profile, FactsSection, FactItem, HeroSection, AboutSection, ResumeHeaderItem, ResumeHeaderText, ResumeItems,
    SkillsSection, SkillsHeader, Sections, ContactSection, ServicesHeader, ServicesItem, TestimonialsHeaderText, TestimonialsItem,
    )

User = get_user_model()



# @receiver(post_save, sender=User)
# def create_user_profile(sender, instance, created, **kwargs):
#     if created and not instance.is_superuser:
        # profile = Profile.objects.create(user=instance)



# from allauth.account.signals import email_confirmed
# from django.dispatch import receiver
# from .models import Profile

# @receiver(email_confirmed)
# def create_profile_after_email_confirmation(request, email_address, **kwargs):
#     user = email_address.user
#     if not user.is_superuser and not hasattr(user, 'profile'):
#         profile = Profile.objects.create(user=user)

from allauth.account.models import EmailAddress
from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Profile

@receiver(post_save, sender=EmailAddress)
def create_profile_when_verified_in_admin(sender, instance, created, **kwargs):
    if instance.verified:
        user = instance.user
        if not user.is_superuser:
            profile, created  = Profile.objects.get_or_create(user=user)

            if created:
                Sections.objects.create(profile=profile)


                default_hero_texts = ["Web Developer", "Backend Expert", "Python Enthusiast"]
                for text in default_hero_texts:
                    HeroSection.objects.create(profile=profile, text=text)

                FactsSection.objects.create(
                    profile=profile,
                    about_facts="Lorem ipsum dolor sit amet, consectetur adipiscing elit, sed do eiusmod tempor incididunt ut labore et dolore magna aliqua."
                    )

                # Create default FactItems
                FactItem.objects.create(profile=profile, title="Projects Completed", number=521)
                FactItem.objects.create(profile=profile, title="Happy Clients", number=389)
                FactItem.objects.create(profile=profile, title="Hours of Support", number=2456)
                FactItem.objects.create(profile=profile, title="Team Members", number=17)

                # Create default AboutSection
                AboutSection.objects.create(
                    profile=profile,
                    header_text="Magnam dolores commodi suscipit. Necessitatibus eius consequatur ex aliquid fuga eum quidem. Sit sint consectetur velit. Quisquam quos quisquam cupiditate. Et nemo qui impedit suscipit alias ea. Quia fugiat sit in iste officiis commodi quidem hic quas.",
                    header_title="UI/UX Designer & Web Developer.",
                    content_text="Officiis eligendi itaque labore et dolorum mollitia officiis optio vero. Quisquam sunt adipisci omnis et ut. Nulla accusantium dolor incidunt officia tempore. Et eius omnis. Cupiditate ut dicta maxime officiis quidem quia. Sed et consectetur qui quia repellendus itaque neque. Aliquid amet quidem ut quaerat cupiditate. Ab et eum qui repellendus omnis culpa magni laudantium dolores.",
                    birth_date="1995-05-01",
                    age=30,
                    website="https://example.com",
                    degree="Bachelor",
                    languages="English, Spanish, French",
                    hobbies="Photography, Hiking, Chess",
                    motto="Stay hungry, stay foolish."
                )

                # Create default skill section
                SkillsHeader.objects.create(profile=profile, text="Magnam dolores commodi suscipit. Necessitatibus eius consequatur ex aliquid fuga eum quidem. Sit sint consectetur velit. Quisquam quos quisquam cupiditate. Et nemo qui impedit suscipit alias ea. Quia fugiat sit in iste officiis commodi quidem hic quas.")

                SkillsSection.objects.create(profile=profile, name="HTML", level=84)
                SkillsSection.objects.create(profile=profile, name="PYTHON", level=100)
                SkillsSection.objects.create(profile=profile, name="DJANGO", level=90)
                SkillsSection.objects.create(profile=profile, name="REACT", level=65)

                
                ContactSection.objects.create( 
                    profile=profile,
                    phone=1234567890,
                    email=user.email,
                    location="New York, USA",
                )

                
                
                # for Resume Section
                ResumeHeaderText.objects.create(
                    profile=profile,
                    header_text="Magnam dolores commodi suscipit. Necessitatibus eius consequatur ex aliquid fuga eum quidem. Sit sint consectetur velit..."
                )

                header_item1 = ResumeHeaderItem.objects.create(
                    profile=profile,
                    header_text="Education"
                )
                header_item2 = ResumeHeaderItem.objects.create(
                    profile=profile,
                    header_text="Working Experience"
                )
                ResumeItems.objects.create(
                    resume_item=header_item1,
                    content_title="Bachelor of Computer Science",
                    date_range="2015 - 2019",
                    text="Studied software development, algorithms, and data structures at Tbilisi State University."
                )
                ResumeItems.objects.create(
                    resume_item=header_item1,
                    content_title="High School Diploma",
                    date_range="2011 - 2015",
                    text="Completed high school with a focus on mathematics and physics."
                )
                ResumeItems.objects.create(
                    resume_item=header_item2,
                    content_title="Cashier at RetailMart",
                    date_range="2017 - 2019",
                    text="Handled daily cash transactions, provided excellent customer service, and maintained accurate sales records in a fast-paced retail environment."
                )


                # Create default header
                ServicesHeader.objects.create(
                    profile=profile,
                    header_text="Magnam dolores commodi suscipit. Necessitatibus eius consequatur ex aliquid fuga eum quidem. Sit sint consectetur velit. Quisquam quos quisquam cupiditate. Et nemo qui impedit suscipit alias ea. Quia fugiat sit in iste officiis commodi quidem hic quas."
                )
                
                # Create default services
                default_services = [
                    {
                        'icon': 'bi bi-briefcase',
                        'title': 'Lorem Ipsum',
                        'content': 'Voluptatum deleniti atque corrupti quos dolores et quas molestias excepturi sint occaecati cupiditate non provident'
                    },
                    {
                        'icon': 'bi bi-card-checklist',
                        'title': 'Dolor Sitema',
                        'content': 'Minim veniam, quis nostrud exercitation ullamco laboris nisi ut aliquip ex ea commodo consequat tarad limino ata'
                    },
                    {
                        'icon': 'bi bi-bar-chart',
                        'title': 'Sed ut perspiciatis',
                        'content': 'Duis aute irure dolor in reprehenderit in voluptate velit esse cillum dolore eu fugiat nulla pariatur'
                    },
                    {
                        'icon': 'bi bi-binoculars',
                        'title': 'Magni Dolores',
                        'content': 'Excepteur sint occaecat cupidatat non proident, sunt in culpa qui officia deserunt mollit anim id est laborum'
                    },
                    {
                        'icon': 'bi bi-brightness-high',
                        'title': 'Nemo Enim',
                        'content': 'At vero eos et accusamus et iusto odio dignissimos ducimus qui blanditiis praesentium voluptatum deleniti atque'
                    },
                    {
                        'icon': 'bi bi-calendar4-week',
                        'title': 'Eiusmod Tempor',
                        'content': 'Et harum quidem rerum facilis est et expedita distinctio. Nam libero tempore, cum soluta nobis est eligendi'
                    }
                ]
                
                for service_data in default_services:
                    ServicesItem.objects.create(
                        profile=profile,
                        **service_data
                    )


                # Testimonials --------------------------
                # Create the header text

                
                TestimonialsHeaderText.objects.create(
                    profile=profile,
                    text="These are sample items and won’t be visible to others. You can delete them — they’re just here to show how it works. Only other users can create real ones for you. You can also change or remove this header text if you prefer."
                )

                # Default testimonial items
                default_testimonials = [
                    {
                        'maker_full_name': 'Alice Johnson',
                        'maker_specialization': 'Project Manager at TechCorp',
                        'maker_text': 'Working with you was an absolute pleasure. Your professionalism and attention to detail are unmatched.'
                    },
                    {
                        'maker_full_name': 'Michael Smith',
                        'maker_specialization': 'Lead Developer at WebWorks',
                        'maker_text': 'You consistently delivered high-quality work under tight deadlines. A valuable team member!'
                    },
                    {
                        'maker_full_name': 'Sophia Martinez',
                        'maker_specialization': 'UX Designer at Creatives Inc.',
                        'maker_text': 'Your ability to translate ideas into functional designs is impressive. Looking forward to collaborating again.'
                    },
                ]

                # Create each testimonial item
                for data in default_testimonials:
                    TestimonialsItem.objects.create(
                        owner_profile=profile,
                        **data
                    )


