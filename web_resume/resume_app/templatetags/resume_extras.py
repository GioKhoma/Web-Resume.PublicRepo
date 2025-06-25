from django import template

register = template.Library()

@register.filter
def all_sections_disabled(sections):
    return not (
        sections.hero or sections.about or sections.facts or
        sections.skills or sections.resume or sections.services or
        sections.testimonials or sections.contact
    )
