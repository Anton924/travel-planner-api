from django.urls import path, include
from rest_framework import routers

from trip.views import ProjectViewSet, PlaceViewSet

router = routers.DefaultRouter()

router.register("projects", ProjectViewSet)
router.register("places", PlaceViewSet)

urlpatterns = [path("", include(router.urls))]

app_name = "trip"
