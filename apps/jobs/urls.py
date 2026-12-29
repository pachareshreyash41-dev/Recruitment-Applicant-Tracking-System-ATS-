from django.urls import path

from . import views

app_name = "jobs"

urlpatterns = [
    path(
        "",
        views.job_list_view,
        name="list",
    ),
    path(
        "create/",
        views.job_create_view,
        name="create",
    ),
    path(
        "<slug:slug>/",
        views.job_detail_view,
        name="detail",
    ),
    path(
        "<slug:slug>/edit/",
        views.job_update_view,
        name="update",
    ),
    path(
        "<slug:slug>/delete/",
        views.job_delete_view,
        name="delete",
    ),
    path(
        "<slug:slug>/publish/",
        views.job_publish_view,
        name="publish",
    ),
    path(
        "<slug:slug>/close/",
        views.job_close_view,
        name="close",
    ),
]