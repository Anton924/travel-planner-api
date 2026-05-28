from rest_framework import viewsets, status
from rest_framework.response import Response

from trip.models import Project, Place
from trip.serializers import (
    ProjectListSerializer,
    ProjectDetailSerializer,
    ProjectCreateSerializer,
    PlaceListSerializer,
    PlaceDetailSerializer,
    PlaceCreateSerializer,
    PlaceUpdateSerializer,
    ProjectUpdateSerializer,
)

class ProjectViewSet(viewsets.ModelViewSet):
    queryset = Project.objects.all()

    def get_serializer_class(self):
        if self.action == "create":
            return ProjectCreateSerializer
        if self.action == "retrieve":
            return ProjectDetailSerializer
        if self.action in ("update", "partial_update"):
            return ProjectUpdateSerializer
        return ProjectListSerializer

    def destroy(self, request, *args, **kwargs):
        project = self.get_object()
        if project.places.filter(visited=True).exists():
            return Response(
                {"error": "Project has viesited places"},
                status=status.HTTP_400_BAD_REQUEST
            )
        return super().destroy(request, *args, **kwargs)


class PlaceViewSet(viewsets.ModelViewSet):
    queryset = Place.objects.all()
    http_method_names = ["get", "post", "patch"]

    def get_queryset(self):
        project_pk = self.kwargs.get("project_pk")
        if project_pk:
            return Place.objects.filter(project_id=project_pk)
        return Place.objects.all()

    def get_serializer_class(self):
        if self.action == "retrieve":
            return PlaceDetailSerializer
        if self.action == "create":
            return PlaceCreateSerializer
        if self.action == "partial_update":
            return PlaceUpdateSerializer
        return PlaceListSerializer

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context["project_id"] = self.kwargs.get("project_pk")
        return context

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(project_id=self.kwargs["project_pk"])
        return Response(serializer.data, status=status.HTTP_201_CREATED)
