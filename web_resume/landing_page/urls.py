from django.urls import path
from . import views

app_name = "landing_page"

urlpatterns = [
    path("el/", views.elements_page, name="elements_page"),
    path("gn/", views.generic_page, name="generic_page"),

    path("", views.landing_page, name="index"),
    path("set_language/", views.set_language, name="set_language"),
]