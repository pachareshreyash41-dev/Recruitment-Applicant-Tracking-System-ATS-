from django.urls import path

from . import views

app_name = "candidates"

urlpatterns = [
    path(
        "",
        views.candidate_list_view,
        name="list",
    ),
    path(
        "create/",
        views.candidate_create_view,
        name="create",
    ),
    path(
        "<int:pk>/",
        views.candidate_detail_view,
        name="detail",
    ),
    path(
        "<int:pk>/edit/",
        views.candidate_update_view,
        name="update",
    ),
    path(
        "<int:pk>/delete/",
        views.candidate_delete_view,
        name="delete",
    ),
    path(
        "<int:pk>/resume/upload/",
        views.resume_upload_view,
        name="resume_upload",
    ),
    path(
        "resume/<int:pk>/download/",
        views.resume_download_view,
        name="resume_download",
    ),
]