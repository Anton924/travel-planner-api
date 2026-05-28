from django.urls import path, include
from rest_framework import routers

from trip.views import ProjectViewSet

router = routers.DefaultRouter()

router.register("projects", ProjectViewSet)

urlpatterns = [path("", include(router.urls))]

app_name = "trip"
