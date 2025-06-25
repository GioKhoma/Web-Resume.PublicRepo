from django.urls import path
from web_resume.resume_app import views
from django.views.generic import TemplateView

app_name = "resume_app"

urlpatterns = [
    path("<uuid:uuid>/", views.public_resume_view, name='public_resume_view'),

    path("edit_profile/", views.edit_profile, name="edit_profile"),

    path("manage_sections/", views.manage_sections, name="manage_sections"),

    path("hero_section_crud/", views.hero_section_crud, name="hero_section_crud"),
    path("hero_section_crud/<int:hero_id>", views.hero_section_crud, name="hero_section_crud"),
    path("edit_background_photo/", views.edit_background_photo, name="edit_background_photo"),
    path("finish_hero_section/", views.finish_hero_section, name="finish_hero_section"),

    path("about_section_edit/", views.about_section_edit, name="about_section_edit"),

    path("fact_section_start_editing/<slug:action>", views.fact_section_start_editing, name="fact_section_start_editing"),
    path("fact_desc_edit/", views.fact_desc_edit, name="fact_desc_edit"),
    path("fact_desc_edit/<slug:action>/", views.fact_desc_edit, name="fact_desc_edit"),
    path("fact_item_crud/", views.fact_item_crud, name="fact_item_crud"),
    path("fact_item_crud/<int:pk>/", views.fact_item_crud, name="fact_item_crud"),

    path("skill_section_start_end/<slug:action>", views.skill_section_start_end, name="skill_section_start_end"),
    path("skill_header_edit/", views.skill_header_edit, name="skill_header_edit"),
    path("skill_header_edit/<slug:action>", views.skill_header_edit, name="skill_header_edit"),
    path("skill_item_crud/", views.skill_item_crud, name="skill_item_crud"),
    path("skill_item_crud/<int:pk>/", views.skill_item_crud, name="skill_item_crud"),

    path("start_end_resume_edit/<str:action>/", views.start_end_resume_edit, name="start_end_resume_edit"),
    path("edit_resume_header_text/", views.edit_resume_header_text, name="edit_resume_header_text"),
    path("edit_resume_header_text/<str:is_cancel>/", views.edit_resume_header_text, name="edit_resume_header_text"),
    path("header_item_crud/", views.header_item_crud, name="header_item_crud"),
    path("header_item_crud/<int:pk>/", views.header_item_crud, name="header_item_crud"),
    path("resume_item_crud/<int:header_item_id>/", views.resume_item_crud, name="resume_item_crud"),
    path("resume_item_crud/<int:header_item_id>/<int:item_id>/", views.resume_item_crud, name="resume_item_crud"),

    path("services_section_start_end/<str:action>/", views.services_section_start_end, name="services_section_start_end"),
    path("edit_service_header_text/", views.edit_service_header_text, name="edit_service_header_text"),
    path("edit_service_header_text/<str:is_cancel>/", views.edit_service_header_text, name="edit_service_header_text"),
    path("service_item_crud/", views.service_item_crud, name="service_item_crud"),
    path("service_item_crud/<int:pk>/", views.service_item_crud, name="service_item_crud"),

    path("testimonials_edit_start_end/<str:action>/", views.testimonials_edit_start_end, name="testimonials_edit_start_end"),
    path("edit_testimonials_header/", views.edit_testimonials_header, name="edit_testimonials_header"),
    path("edit_testimonials_header/<str:is_cancel>/", views.edit_testimonials_header, name="edit_testimonials_header"),
    path("edit_testimonials_items/<int:pk>/", views.edit_testimonials_items, name="edit_testimonials_items"),
    path("edit_testimonials_items/<int:pk>/<str:action>/", views.edit_testimonials_items, name="edit_testimonials_items"),
    path("make_testimonials_for_other/<uuid:profile_uuid>/", views.make_testimonials_for_other, name="make_testimonials_for_other"),

    path("notifications/", views.notifications, name="notifications"),
    path("notifications/<int:pk>/", views.notifications, name="notifications"),
    path("manage_receivevd_testimonials/<int:pk>/<str:action>/", views.manage_receivevd_testimonials, name="manage_receivevd_testimonials"),
    path("auto_update_notification_count/", views.auto_update_notification_count, name="auto_update_notification_count"),

    path("manage_followings/<str:action>/<uuid:profile_uuid>/", views.manage_followings, name="manage_followings"),
    path("manage_followings/<str:action>/<uuid:profile_uuid>/<str:from_modal>/", views.manage_followings, name="manage_followings"),
    path("follow_list/<uuid:profile_uuid>/<str:action>/", views.follow_list, name="follow_list"),


    path("contact_view/<uuid:uuid>", views.contact_view, name="contact_view"),
    path("edit_contact/", views.edit_contact, name="edit_contact"),

    path("auth_alert/", views.auth_alert, name="auth_alert"),
    path("auth_alert/<path:next_step>/", views.auth_alert, name="auth_alert"),

    path("language_switch_modal/", TemplateView.as_view(template_name="resume_app/edit_profile/switch_language_modal.html"), name="language_switch_modal"),


]