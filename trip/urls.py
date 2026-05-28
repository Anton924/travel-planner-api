from django.urls import path, include
from rest_framework import routers

from trip.views import ProjectViewSet, PlaceViewSet

router = routers.DefaultRouter()

router.register("projects", ProjectViewSet, basename="project")
router.register("places", PlaceViewSet, basename="place")

urlpatterns = [
    path("", include(router.urls)),
    path(
        "projects/<int:project_pk>/places/",
        PlaceViewSet.as_view({"get": "list", "post": "create"}),
        name="project-places-list"
    ),
    path(
        "projects/<int:project_pk>/places/<int:pk>/",
        PlaceViewSet.as_view({"get": "retrieve", "patch": "partial_update"}),
        name="project-places-detail"
    ),
]

app_name = "trip"
