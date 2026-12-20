from django.urls import path

from apps.pets import views

app_name = "pets"

urlpatterns = [
    path("", views.pet_list, name="list"),
    path("search/", views.pet_search, name="search"),
    path("<int:external_id>/", views.pet_detail, name="detail"),
]
