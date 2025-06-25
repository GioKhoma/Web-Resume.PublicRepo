from django.urls import path
from . import views

app_name = "feed_app"

urlpatterns = [
    path("profiles/", views.profiles_feed, name="profiles_feed"),
    path("enable_disable_filter/<str:action>/", views.enable_disable_filter, name="enable_disable_filter"),
    path("manage_followings/<str:action>/<uuid:profile_uuid>/", views.manage_followings, name="manage_followings"),

    path("vacancies/", views.vacancies_feed, name="vacancies_feed"),
    path("add_vacancy/", views.add_vacancy, name="add_vacancy"),
    path("organization_field_visibility/", views.organization_field_visibility, name="organization_field_visibility"),
    path("publishing_date_toggle/", views.publishing_date_toggle, name="publishing_date_toggle"),
    path("vacancy_detail/<uuid:vacancy_uuid>/", views.vacancy_detail, name="vacancy_detail"),


    path("create_company/", views.create_company, name="create_company"),
    path("edit_or_delete_company/<uuid:company_uuid>/", views.edit_or_delete_company, name="edit_or_delete_company"),
    path("company_detail/<uuid:company_uuid>/", views.company_detail, name="company_detail"),
    path("companies/", views.companies_page, name="companies_page"),



]