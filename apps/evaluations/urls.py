from django.urls import path

from . import views

app_name = "evaluations"

urlpatterns = [
    path("", views.evaluation_list_view, name="list"),
    path("create/", views.evaluation_create_view, name="create"),
    path("<int:pk>/", views.evaluation_detail_view, name="detail"),
    path("<int:pk>/edit/", views.evaluation_update_view, name="update"),
    path("<int:pk>/submit/", views.evaluation_submit_view, name="submit"),
    path("<int:pk>/review/", views.evaluation_review_view, name="review"),
    path("<int:pk>/delete/", views.evaluation_delete_view, name="delete"),
]