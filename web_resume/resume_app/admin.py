from django.contrib import admin
from .models import (Profile, HeroSection, AboutSection,
    FactsSection, SkillsSection, ServicesHeader, ServicesItem, TestimonialsHeaderText, TestimonialsItem, ContactSection,
    FactItem, SkillsHeader, Sections, ResumeHeaderItem, ResumeHeaderText, ResumeItems, Notification
    )

admin.site.register(Profile)
admin.site.register(Sections)
admin.site.register(HeroSection)
admin.site.register(AboutSection)
admin.site.register(FactsSection)
admin.site.register(FactItem)
admin.site.register(SkillsHeader)
admin.site.register(SkillsSection)
admin.site.register(ResumeHeaderItem)
admin.site.register(ResumeHeaderText)
admin.site.register(ResumeItems)
admin.site.register(ServicesHeader)
admin.site.register(ServicesItem)
admin.site.register(TestimonialsHeaderText)
admin.site.register(TestimonialsItem)
admin.site.register(ContactSection)

admin.site.register(Notification)
