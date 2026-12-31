from django.urls import path

from . import views

app_name = "applications"

urlpatterns = [
    path("", views.application_list_view, name="list"),
    path("create/", views.application_create_view, name="create"),
    path("<int:pk>/", views.application_detail_view, name="detail"),
    path("<int:pk>/edit/", views.application_update_view, name="update"),
    path("<int:pk>/status/", views.application_status_view, name="status"),
    path("<int:pk>/delete/", views.application_delete_view, name="delete"),
]