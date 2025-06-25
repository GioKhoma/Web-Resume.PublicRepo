from django.shortcuts import render, get_object_or_404, redirect
from django.http import HttpResponse
from django.contrib.auth.decorators import login_required
from .models import (
    Profile, HeroSection, FactsSection, FactItem, AboutSection, SkillsHeader, ServicesHeader, ServicesItem,
    SkillsSection, Sections, ContactSection, ResumeHeaderText, ResumeHeaderItem, ResumeItems, TestimonialsHeaderText,
    TestimonialsItem, Notification)

from .forms import (
    HeroSectionForm, AboutSectionForm, SkillsHeaderForm, SkillsSectionForm, ProfileForm, ResumeHeaderTextForm,
    ProfileBackgroundPhotoForm, ContactForm, SectionsForm, ContactSectionForm, ResumeHeaderItemForm, ResumeItemsForm,
    ServicesHeaderForm, ServicesItemForm, TestimonialsHeaderTextForm, TestimonialsItemForm)

from .services import create_testimonial_notification, make_notification_while_follow

from django.views.decorators.csrf import csrf_exempt
from django.core.mail import send_mail
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.conf import settings
from django.contrib import messages
from datetime import datetime
from django.http import JsonResponse


def public_resume_view(request, uuid):

    profile = Profile.objects.get(uuid=uuid)
    if not profile:
        return HttpResponse("Profile has been deleted!!!", status=404)
    
    if request.user.is_authenticated:
        logged_profile = Profile.objects.get(user=request.user)
    else:
        logged_profile = None

    sections = Sections.objects.get(profile=profile)

    heros = HeroSection.objects.filter(profile=profile)

    fact_text = FactsSection.objects.get(profile=profile)
    fact_items = FactItem.objects.filter(profile=profile)

    about_section = AboutSection.objects.get(profile=profile)

    skill_header = SkillsHeader.objects.get(profile=profile)
    skill_items = SkillsSection.objects.filter(profile=profile)
    left_column = skill_items[::2]  # even-indexed
    right_column = skill_items[1::2]  # odd-indexed

    contact_form = ContactForm()
    contact_section = ContactSection.objects.get(profile=profile)

    resume_header_text = ResumeHeaderText.objects.get(profile=profile)

    resume_header_items = ResumeHeaderItem.objects.filter(profile=profile)
    resume_items = ResumeItems.objects.select_related('resume_item').filter(resume_item__in=resume_header_items)

    # Group resume items by their related header
    grouped_resume_items = {}
    for header in resume_header_items:
        grouped_resume_items[header] = [item for item in resume_items if item.resume_item_id == header.id]

    service_header = ServicesHeader.objects.get(profile=profile)
    service_items = ServicesItem.objects.filter(profile=profile)

    testimonials_header = TestimonialsHeaderText.objects.get(profile=profile)
    testimonials_items = TestimonialsItem.objects.filter(
        owner_profile=profile,
        visibility=True,
        
    )

    unseened_notifications = Notification.objects.filter(receiver=profile, is_read=False).count()

    context = {
        "profile": profile,

        "sections": sections,

        "heros": heros,
        "fact_text": fact_text,
        "facts": fact_items,
        "about_section": about_section,

        "skill_header": skill_header,
        "skill_items": skill_items,
        "left_column": left_column, 
        "right_column": right_column,

        "contact_form": contact_form, 
        "contact_section": contact_section,

        "resume_header_text": resume_header_text,
        'grouped_resume_items': grouped_resume_items,

        "service_header": service_header,
        "service_items": service_items,

        "testimonials_header": testimonials_header,
        "testimonials_items": testimonials_items,

        "unseened_notifications": unseened_notifications,

        "logged_profile": logged_profile,

    }

    return render(request, "resume_app/index.html", context)


@login_required
def manage_sections(request):
    profile = Profile.objects.get(user=request.user)
    sections = Sections.objects.get(profile=profile)

    if request.method == "POST":
        form = SectionsForm(request.POST, instance=sections)
        if form.is_valid():
            form.save()
            messages.success(request, "Sections Updated Successfully!")
            
            return redirect("resume_app:public_resume_view", uuid=profile.uuid)
    else:
        form = SectionsForm(instance=sections)

    return render(request, "resume_app/for_edit_sections/manage_sections/manage_section_modal.html", {"form": form})



@login_required
def edit_profile(request):
    profile = Profile.objects.get(user=request.user)

    if request.method == "POST":
        template_name = "resume_app/edit_profile/updated_profile_obj.html"
        form = ProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            profile = form.save()
            context = {"profile": profile}
            messages.success(request, "Profile Updated Successfully!")

    else:
        template_name = "resume_app/edit_profile/edit_profile_modal.html"
        form = ProfileForm(instance=profile)
        context = {"form": form}

    return render(request, template_name, context)

@login_required
def edit_background_photo(request):
    profile = Profile.objects.get(user=request.user)
    heros = HeroSection.objects.filter(profile=profile)

    if request.method == "POST":
        template_name = "resume_app/for_edit_sections/hero_section/background_photo_obj.html"
        form = ProfileBackgroundPhotoForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            profile = form.save()
            context = {"profile": profile, "heros": heros}
            messages.success(request, "Background Picture Updated Successfully!")

    else:
        template_name = "resume_app/for_edit_sections/hero_section/edit_background_photo_modal.html"
        form = ProfileBackgroundPhotoForm(instance=profile)
        context = {"form": form}

    return render(request, template_name, context)


@login_required
def hero_section_crud(request, hero_id=None):
    profile = Profile.objects.get(user=request.user)
    heros = HeroSection.objects.filter(profile=profile)

    if request.method == "POST":
        form = HeroSectionForm(request.POST)
        if form.is_valid():
            hero = form.save(commit=False)
            hero.profile = profile
            hero.save()
            form = HeroSectionForm() 

    elif request.method == "GET":
        form = HeroSectionForm()

    elif request.method == "DELETE":
        HeroSection.objects.get(id=hero_id).delete()
        return HttpResponse("")


    context = {
        "form": form,
        "profile": profile,
        "heros": heros,
    }

    return render(request, "resume_app/for_edit_sections/hero_section/hero_section_crud.html", context)

@login_required
def finish_hero_section(request):
    profile = Profile.objects.get(user=request.user)
    messages.success(request, "Hero Section Update Successfully!")
    return redirect("resume_app:public_resume_view", uuid=profile.uuid)



@login_required
def about_section_edit(request):
    print('headeeeeeeeeeerrrrrrr', request.headers)

    profile = Profile.objects.get(user=request.user)
    about_section = AboutSection.objects.get(profile=profile)

    if request.method == "POST":
        template_name = "resume_app/for_edit_sections/about_section/about_section_finished.html"
        form = AboutSectionForm(request.POST, instance=about_section)
        if form.is_valid():
            about_section = form.save()
            context = {"profile": profile, "about_section": about_section}
            messages.success(request, "About Section Updated Successfully!")
    
    else:
        form = AboutSectionForm(instance=about_section)
        template_name = "resume_app/for_edit_sections/about_section/about_section_form.html"
        context = {"profile": profile, "form": form}

    return render(request, template_name, context)


from .forms import FactsSectionForm, FactItemForm

@login_required
def fact_section_start_editing(request, action):
    if action == "start":
        template_name = "resume_app/for_edit_sections/fact_section/starting_edit.html"
    elif action == "end":
        template_name = "resume_app/for_edit_sections/fact_section/fact_section_finished.html"
        messages.success(request, "Fact Section Updated Successfully!")
    profile = Profile.objects.get(user=request.user)
    fact_text = FactsSection.objects.get(profile=profile)
    facts = FactItem.objects.filter(profile=profile)
    
    context = {
        "profile": profile,
        "fact_text": fact_text,
        "facts": facts,
    }

    return render(request, template_name, context)

@login_required
def fact_desc_edit(request, action=None):
    profile = Profile.objects.get(user=request.user)
    fact_text = FactsSection.objects.get(profile=profile)

    if request.method == "POST":
        template_name = "resume_app/for_edit_sections/fact_section/fact_desc_obj.html"
        if action == 'cancel':
            context = {"text": fact_text}
        elif action == 'save':
            form = FactsSectionForm(request.POST, instance=fact_text)
            if form.is_valid():
                text = form.save()
                context = {"text": text}
            
    else:
        form = FactsSectionForm(instance=fact_text)
        template_name = "resume_app/for_edit_sections/fact_section/fact_desc_edit_form.html"
        context = {
            "form":form, 
            "profile": profile,
            "fact_text": fact_text,
        }

    return render(request, template_name, context)


@login_required
def fact_item_crud(request, pk=None):
    profile = Profile.objects.get(user=request.user)

    if pk:
        fact = FactItem.objects.get(id=pk)
        if request.method == "POST":
            template_name = "resume_app/for_edit_sections/fact_section/fact_item_obj.html"
            form = FactItemForm(request.POST, instance=fact)
            if form.is_valid():
                fact = form.save()
            context = {"fact": fact}

        elif request.method == "GET":
            template_name = "resume_app/for_edit_sections/fact_section/fact_item_modal.html"
            form = FactItemForm(instance=fact)
            context = {"form": form, "fact": fact}

        elif request.method == "DELETE":
            fact.delete()
            return HttpResponse("")
    else:
        if request.method == "POST":
            template_name = "resume_app/for_edit_sections/fact_section/fact_item_obj.html"
            form = FactItemForm(request.POST)
            if form.is_valid():
                fact = form.save(commit=False)
                fact.profile = profile
                fact.save()
                context = {"fact": fact}
        else:
            template_name = "resume_app/for_edit_sections/fact_section/fact_item_modal.html"
            form = FactItemForm()
            context = {"form": form, "action": "create"}

    
    return render(request, template_name, context)

@login_required
def skill_section_start_end(request, action):
    profile = Profile.objects.get(user=request.user)

    if action == 'start':
        template_name = "resume_app/for_edit_sections/skills_section/skill_section_start_edit.html"
    elif action == 'end':
        template_name = "resume_app/for_edit_sections/skills_section/skill_section_finished.html"
        messages.success(request, "Skill Section Updated Successfully!")
    profile = Profile.objects.get(user=request.user)

    skill_header = SkillsHeader.objects.get(profile=profile)

    skill_items = SkillsSection.objects.filter(profile=profile)
    left_column = skill_items[::2]  # even-indexed
    right_column = skill_items[1::2]  # odd-indexed

    context = {
        "profile": profile,

        "skill_header": skill_header,
        "skill_items": skill_items,
        "left_column": left_column, 
        "right_column": right_column
    }
    return render(request, template_name, context)



@login_required
def skill_header_edit(request, action=None):
    profile = Profile.objects.get(user=request.user)
    skill_header = SkillsHeader.objects.get(profile=profile)

    if request.method == "POST":
        template_name = "resume_app/for_edit_sections/skills_section/skill_header_obj.html"
        if action == 'cancel':
            context = {"skill_header": skill_header}
        elif action == 'save':
            form = SkillsHeaderForm(request.POST, instance=skill_header)
            if form.is_valid():
                header = form.save()
                context = {"skill_header": header}
            
    else:
        form = SkillsHeaderForm(instance=skill_header)
        template_name = "resume_app/for_edit_sections/skills_section/skill_header_edit_form.html"
        context = {
            "form": form, 
            "profile": profile,
            "skill_header": skill_header,
        }

    return render(request, template_name, context)

@login_required
def skill_item_crud(request, pk=None):
    profile = Profile.objects.get(user=request.user)

    if pk:
        skill = SkillsSection.objects.get(id=pk)
        if request.method == "POST":
            template_name = "resume_app/for_edit_sections/skills_section/skill_item_obj.html"
            form = SkillsSectionForm(request.POST, instance=skill)
            if form.is_valid():
                skill = form.save()
            context = {"skill": skill}

        elif request.method == "GET":
            template_name = "resume_app/for_edit_sections/skills_section/skill_item_modal.html"
            form = SkillsSectionForm(instance=skill)
            context = {"form": form, "skill": skill}

        elif request.method == "DELETE":
            skill.delete()
            return HttpResponse("")
    else:
        if request.method == "POST":
            template_name = "resume_app/for_edit_sections/skills_section/skill_item_obj.html"
            form = SkillsSectionForm(request.POST)
            if form.is_valid():
                skill = form.save(commit=False)
                skill.profile = profile
                skill.save()

                # Count total skills for this profile
                total_skills = SkillsSection.objects.filter(profile=profile).count()
                target_column = "left" if total_skills % 2 == 0 else "right"

                context = {"skill": skill, "target_column": target_column}
        else:
            template_name = "resume_app/for_edit_sections/skills_section/skill_item_modal.html"
            form = SkillsSectionForm()

            # Count total skills for this profile
            total_skills = SkillsSection.objects.filter(profile=profile).count()
            target_column = "left" if total_skills % 2 == 0 else "right"

            context = {"form": form, "action": "create", "target_column": target_column}

    return render(request, template_name, context)


def contact_view(request, uuid):
    # Use get_object_or_404 to safely get profile or 404 if not found
    profile = get_object_or_404(Profile, uuid=uuid)
    contact = ContactSection.objects.get(profile=profile)
    contact_section = ContactSection.objects.get(profile=profile)

    if request.method == 'POST':
        form = ContactForm(request.POST)
        current_year = datetime.now().year
        if form.is_valid():
            cd = form.cleaned_data
            context = {
                'resume_owner': profile.full_name,
                'from_name': cd['name'],
                'from_email': cd['email'],
                'subject': cd['subject'],
                'message': cd['message'],
                'current_year': current_year,
            }

            # Plain-text fallback message
            text_content = f"From: {cd['name']} <{cd['email']}>\n\n{cd['message']}"
            html_content = render_to_string('resume_app/contact_section/email.html', context)

            msg = EmailMultiAlternatives(
                subject=cd['subject'],
                body=text_content,
                from_email=settings.DEFAULT_FROM_EMAIL,
                to=[contact.email],
                reply_to=[cd['email']],
            )
            # Attach the HTML content with MIME type
            msg.attach_alternative(html_content, "text/html")
            msg.send()

            messages.success(request, "Your message has been sent. Thank you!")
            form = ContactForm()  # Clear the form after successful send

    context = {
        "contact_form": form,
        "profile": profile,
        "contact_section": contact_section,
    }

    return render(request, "resume_app/sections_fragments/_contact_section.html", context)


@login_required
def edit_contact(request):
    profile = Profile.objects.get(user=request.user)
    contact_section = ContactSection.objects.get(profile=profile)
    contact_form = ContactForm()

    if request.method == "POST":
        template_name = "resume_app/sections_fragments/_contact_section.html"
        form = ContactSectionForm(request.POST, instance=contact_section)
        if form.is_valid():
            contact_section = form.save()
            context = {"profile": profile, "contact_section": contact_section, "contact_form": contact_form}
            messages.success(request, "Contact Section Updated Successfully!")
    
    else:
        form = ContactSectionForm(instance=contact_section)
        template_name = "resume_app/for_edit_sections/contact_section/contact_section_form.html"
        context = {"profile": profile, "form": form, "contact_form": contact_form}

    return render(request, template_name, context)


@login_required
def start_end_resume_edit(request, action):
    profile = Profile.objects.get(user=request.user)

    resume_header_text = ResumeHeaderText.objects.get(profile=profile)

    resume_header_items = ResumeHeaderItem.objects.filter(profile=profile)
    resume_items = ResumeItems.objects.select_related('resume_item').filter(resume_item__in=resume_header_items)

    # Group resume items by their related header
    grouped_resume_items = {}
    for header in resume_header_items:
        grouped_resume_items[header] = [item for item in resume_items if item.resume_item_id == header.id]

    if action == "start":
        template_name = "resume_app/for_edit_sections/resume_section/resume_start_edit.html"
    elif action == "end":
        template_name = "resume_app/sections_fragments/_resume_section.html"
        messages.success(request, "Resume Section Updated Successfully!")

    context = {
        "profile": profile,
        "resume_header_text": resume_header_text,
        'grouped_resume_items': grouped_resume_items,
    }

    return render(request, template_name, context)
            

@login_required
def edit_resume_header_text(request, is_cancel=None):
    profile = Profile.objects.get(user=request.user)
    resume_header_text = ResumeHeaderText.objects.get(profile=profile)

    if request.method == "POST":
        template_name = "resume_app/for_edit_sections/resume_section/resume_header_text_obj.html"
        resume_header_text_form = ResumeHeaderTextForm(request.POST, instance=resume_header_text)
        if resume_header_text_form.is_valid():
            updated_header_text = resume_header_text_form.save()
            context = {
                "resume_header_text_form": resume_header_text_form,
                "updated_header_text": updated_header_text,
                }

    else:
        if is_cancel:
            template_name = "resume_app/for_edit_sections/resume_section/resume_header_text_obj.html"
            context = {"updated_header_text": resume_header_text}
        else:
            template_name = "resume_app/for_edit_sections/resume_section/resume_header_text_form.html"
            resume_header_text_form = ResumeHeaderTextForm(instance=resume_header_text)
            context = {"resume_header_text_form": resume_header_text_form}

    return render(request, template_name, context)


@login_required
def header_item_crud(request, pk=None):
    profile = Profile.objects.get(user=request.user)

    if pk:
        header_item = ResumeHeaderItem.objects.get(id=pk)
        items = ResumeItems.objects.filter(resume_item=header_item)
        if request.method == "POST":
            template_name = "resume_app/for_edit_sections/resume_section/resume_header_item_obj.html"
            form = ResumeHeaderItemForm(request.POST, instance=header_item)
            if form.is_valid():
                header_item = form.save()
                context = {"form": form, "header_item": header_item, "items": items}
                return render(request, template_name, context)
                
        elif request.method == "GET":
            template_name = "resume_app/for_edit_sections/resume_section/header_item_modal.html"
            form = ResumeHeaderItemForm(instance=header_item)
            context = {"form": form, "header_item": header_item}
            return render(request, template_name, context)
        
        elif request.method == "DELETE":
            header_item.delete()
            return HttpResponse("")

    else:
        if request.method == "POST":
            template_name = "resume_app/for_edit_sections/resume_section/resume_header_item_obj.html"
            form = ResumeHeaderItemForm(request.POST)
            if form.is_valid():
                header_item = form.save(commit=False)
                header_item.profile = profile
                header_item.save()
                context = {"form": form, "header_item": header_item}
                return render(request, template_name, context)
                
        else:
            template_name = "resume_app/for_edit_sections/resume_section/header_item_modal.html"
            form = ResumeHeaderItemForm()
            context = {"form": form, "action": "create"}
            return render(request, template_name, context)

    return render(request, template_name, context)

@login_required
def resume_item_crud(request, header_item_id, item_id=None):
    profile = Profile.objects.get(user=request.user)
    header_item = ResumeHeaderItem.objects.get(id=header_item_id)

    if item_id:
        item = ResumeItems.objects.get(id=item_id)
        if request.method == "POST":
            template_name = "resume_app/for_edit_sections/resume_section/resume_item_obj.html"
            form = ResumeItemsForm(request.POST, instance=item)
            if form.is_valid():
                item = form.save()
                context = {"form": form, "item": item, "header_item":header_item}
                return render(request, template_name, context)
                
        elif request.method == "GET":
            template_name = "resume_app/for_edit_sections/resume_section/item_modal.html"
            form = ResumeItemsForm(instance=item)
            context = {"form": form, "item": item, "header_item":header_item}
            return render(request, template_name, context)
        
        elif request.method == "DELETE":
            item.delete()
            return HttpResponse("")
    else:
        if request.method == "POST":
            template_name = "resume_app/for_edit_sections/resume_section/resume_item_obj.html"
            form = ResumeItemsForm(request.POST)
            if form.is_valid():
                item = form.save(commit=False)
                item.resume_item = header_item
                item.save()
                context = {"form": form, "header_item":header_item, "item": item}
                return render(request, template_name, context)
                
        else:
            template_name = "resume_app/for_edit_sections/resume_section/item_modal.html"
            form = ResumeItemsForm()
            context = {"form": form, "action": "create", "header_item": header_item}
            return render(request, template_name, context)


@login_required
def services_section_start_end(request, action):
    profile = Profile.objects.get(user=request.user)
    service_header = ServicesHeader.objects.get(profile=profile)
    service_items = ServicesItem.objects.filter(profile=profile)

    if action == "start":
        template_name = "resume_app/for_edit_sections/service_section/service_start_edit.html"
    elif action == "end":
        template_name = "resume_app/for_edit_sections/service_section/service_finished.html"
        messages.success(request, "Services Section Updated Successfully!")

    context = {
        "profile": profile, 
        "service_header": service_header,
        "service_items": service_items,
    }

    return render(request, template_name, context)


@login_required
def edit_service_header_text(request, is_cancel=None):
    profile = Profile.objects.get(user=request.user)
    service_header = ServicesHeader.objects.get(profile=profile)

    if request.method == "POST":
        template_name = "resume_app/for_edit_sections/service_section/service_header_text_obj.html"
        form = ServicesHeaderForm(request.POST, instance=service_header)
        if form.is_valid():
            updated_header_text = form.save()
            context = {
                # "form": form,
                "updated_header_text": updated_header_text,
                }

    else:
        if is_cancel:
            template_name = "resume_app/for_edit_sections/service_section/service_header_text_obj.html"
            context = {"updated_header_text": service_header}
        else:
            template_name = "resume_app/for_edit_sections/service_section/service_header_text_form.html"
            form = ServicesHeaderForm(instance=service_header)
            context = {"form": form}

    return render(request, template_name, context)


@login_required
def service_item_crud(request, pk=None):
    profile = Profile.objects.get(user=request.user)

    if pk:
        service_item = ServicesItem.objects.get(id=pk)
        if request.method == "POST":
            template_name = "resume_app/for_edit_sections/service_section/service_item_obj.html"
            form = ServicesItemForm(request.POST, instance=service_item)
            if form.is_valid():
                item = form.save()
                context = {"form": form, "item": item}
                return render(request, template_name, context)
                
        elif request.method == "GET":
            template_name = "resume_app/for_edit_sections/service_section/service_item_modal.html"
            form = ServicesItemForm(instance=service_item)
            context = {"form": form, "item": service_item}
            return render(request, template_name, context)
        
        elif request.method == "DELETE":
            service_item.delete()
            return HttpResponse("")

    else:
        if request.method == "POST":
            template_name = "resume_app/for_edit_sections/service_section/service_item_obj.html"
            form = ServicesItemForm(request.POST)
            if form.is_valid():
                item = form.save(commit=False)
                item.profile = profile
                item.save()
                context = {"form": form, "item": item}
                return render(request, template_name, context)
                
        else:
            template_name = "resume_app/for_edit_sections/service_section/service_item_modal.html"
            form = ServicesItemForm()
            context = {"form": form, "action": "create"}
            return render(request, template_name, context)

    return render(request, template_name, context)


@login_required
def testimonials_edit_start_end(request, action):
    profile = Profile.objects.get(user=request.user)
    testimonials_header = TestimonialsHeaderText.objects.get(profile=profile)
    
    if action == "start":
        testimonials_items = TestimonialsItem.objects.filter(owner_profile=profile)
        template_name = "resume_app/for_edit_sections/testimonials_section/testimonials_start_edit.html"
    elif action == "end":
        testimonials_items = TestimonialsItem.objects.filter(owner_profile=profile, visibility=True)
        template_name = "resume_app/sections_fragments/_testimonials_section.html"
        messages.success(request, "Testimonials Section Updated Successfully!")

    context = {
        "profile": profile,
        "testimonials_header": testimonials_header,
        "testimonials_items": testimonials_items,
    }

    return render(request, template_name, context)


@login_required
def edit_testimonials_header(request, is_cancel=None):
    profile = Profile.objects.get(user=request.user)
    testimonials_header = TestimonialsHeaderText.objects.get(profile=profile)

    if request.method == "POST":
        template_name = "resume_app/for_edit_sections/testimonials_section/testimonials_header_obj.html"
        form = TestimonialsHeaderTextForm(request.POST, instance=testimonials_header)
        if form.is_valid():
            updated_header_text = form.save()
            context = {
                # "form": form,
                "updated_header_text": updated_header_text,
                }

    else:
        if is_cancel:
            template_name = "resume_app/for_edit_sections/testimonials_section/testimonials_header_obj.html"
            context = {"updated_header_text": testimonials_header}
        else:
            template_name = "resume_app/for_edit_sections/testimonials_section/testimonials_header_form.html"
            form = TestimonialsHeaderTextForm(instance=testimonials_header)
            context = {"form": form}

    return render(request, template_name, context)


@login_required
def edit_testimonials_items(request, pk, action=None):
    item = TestimonialsItem.objects.get(id=pk)

    if request.method == "DELETE":
        item.delete()
        return HttpResponse("")

    elif request.method == "POST":
        if action == "disable":
            item.visibility = False
            item.save()
        else:
            item.visibility = True
            item.save()
        
        template_name = "resume_app/for_edit_sections/testimonials_section/testimonials_item_obj.html"
        context = {"item": item}

    return render(request, template_name, context)
    
    
            
@login_required
def make_testimonials_for_other(request, profile_uuid):
    testimonials_owner = Profile.objects.get(uuid=profile_uuid)
    testimonials_maker = Profile.objects.get(user=request.user)

    if request.method == "POST":
        form = TestimonialsItemForm(request.POST)
        if form.is_valid():
            new_item = form.save(commit=False)
            new_item.owner_profile = testimonials_owner
            new_item.maker_profile = testimonials_maker
            new_item.visibility = False
            new_item.save()

            # Create Notification for Testimonails Owner to approve/reject it
            create_testimonial_notification(
                testimonials_owner=testimonials_owner,
                testimonials_maker=testimonials_maker,
                testimonial_text=form.cleaned_data.get('maker_text'),
                test_item=new_item,
            )

            success_message = (
                f"Your testimonial for {testimonials_owner.full_name} has been submitted successfully. "
                f"It will appear on their profile after approval."
            )
            messages.success(request, success_message)
            return HttpResponse(status=200)

    else:
        template_name = "resume_app/for_edit_sections/testimonials_section/testimonials_modal.html"
        form = TestimonialsItemForm()
        context = {"form": form, "owner": testimonials_owner}

        return render(request, template_name, context)
    

@login_required
def notifications(request, pk=None):
    profile = Profile.objects.get(user=request.user)
    all_notifications = Notification.objects.filter(receiver=profile).order_by('-created_at')
    unseened = Notification.objects.filter(receiver=profile, is_read=False)
    if request.method == "GET":
        context = {
            "profile": profile,
            "all_notifications": all_notifications,
            "unseened": unseened,
        }

        return render(request, "resume_app/notifications/notifications_modal.html", context)
    elif request.method == "POST":
        for item in unseened:
            item.is_read = True
            item.save()
        return HttpResponse("")
        
    elif request.method == "DELETE":
        item = Notification.objects.get(id=pk)
        item.delete()
        return HttpResponse("")


@login_required
def manage_receivevd_testimonials(request, pk, action):
    item = TestimonialsItem.objects.get(id=pk)
    notification = Notification.objects.get(testimonial_item=item)
    if action == "accept":
        item.visibility = True
        notification.action_finished = True
        item.save()
        notification.save()
        template_name = "resume_app/notifications/accepted_testimonial_obj.html"
        context = {"item": item, "notification": notification}
        messages.success(request, "Testimonial Accepted!")
        return render(request, template_name, context)

    elif action == "decline":
        item.visibility = False
        notification.action_finished = True
        item.save()
        notification.save()
        messages.success(request, "Testimonial Declined!")
        return HttpResponse("")
    

@login_required
def auto_update_notification_count(request):
    print("dauwyo--------------------------------")
    profile = Profile.objects.get(user=request.user)
    unseened_notifications = Notification.objects.filter(receiver=profile, is_read=False).count()

    context = {
        "unseened_notifications": unseened_notifications
    }

    return render(request, "resume_app/notifications/notification_update_cycle.html", context)
    

@login_required
def manage_followings(request, action, profile_uuid, from_modal=None):
    profile = Profile.objects.get(user=request.user)
    target_profile = Profile.objects.get(uuid=profile_uuid)

    if from_modal:
        template_name = "resume_app/manage_follows/follow_manage_modal_obj.html"
    else:
        template_name = "resume_app/manage_follows/following_obj.html"

    if action == "follow":
        profile.following.add(target_profile)
        profile.save()
        make_notification_while_follow(profile, target_profile)
    elif action == "unfollow":
        profile.following.remove(target_profile)
        profile.save()

    context = {
        "profile": target_profile, 
        "logged_profile": profile
    }

    return render(request, template_name, context)


def follow_list(request, profile_uuid, action):
    profile = Profile.objects.get(uuid=profile_uuid)
    logged_profile = Profile.objects.get(user=request.user)

    if action == "followers":
        follow_list = profile.followers.all()
        context = {"follow_list": follow_list, "follow_type": "followers", "profile": profile, "logged_profile": logged_profile}
    elif action == "followings":
        follow_list = profile.following.all()
        context = {"follow_list": follow_list, "follow_type": "followings", "profile": profile, "logged_profile": logged_profile}
    

    return render(request, "resume_app/manage_follows/follow_list.html", context)


def auth_alert(request, next_step=None):
    template_name = "feed_app/login_required_modal.html"
    if next_step:
        context = {"next_step": next_step}
    else:
        context = {}
    return render(request, template_name, context)

