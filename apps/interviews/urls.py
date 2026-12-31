from django.urls import path

from . import views

app_name = "interviews"

urlpatterns = [
    path("", views.interview_list_view, name="list"),
    path("create/", views.interview_create_view, name="create"),
    path("<int:pk>/", views.interview_detail_view, name="detail"),
    path("<int:pk>/edit/", views.interview_update_view, name="update"),
    path("<int:pk>/feedback/", views.interview_feedback_view, name="feedback"),
    path("<int:pk>/cancel/", views.interview_cancel_view, name="cancel"),
    path("<int:pk>/delete/", views.interview_delete_view, name="delete"),
]