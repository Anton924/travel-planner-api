from rest_framework import viewsets, mixins, status
from rest_framework.response import Response

from trip.models import Project
from trip.serializers import ProjectSerializer


class ProjectViewSet(
    viewsets.ModelViewSet
):
    queryset = Project.objects.all()
    serializer_class = ProjectSerializer

    def destroy(self, request, *args, **kwargs):
        project = self.get_object()
        if project.places.filter(visited=True).exists():
            return Response(
                {"error": "Project has visited places!"},
                status=status.HTTP_400_BAD_REQUEST
            )
        return super().destroy(request, *args, **kwargs)
