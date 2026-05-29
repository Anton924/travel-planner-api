from rest_framework import serializers

from trip.models import Project, Place
from trip.services import get_artwork


class PlaceListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Place
        fields = ("id", "external_id", "title", "visited")


class PlaceCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Place
        fields = ("id", "external_id", "notes", "visited")

    def validate(self, attrs):
        data = super().validate(attrs)
        count = Place.objects.filter(project_id=self.context["project_id"]).count()
        Project.validate_place_limit(count + 1, serializers.ValidationError)
        if Project.objects.filter(project_id=self.context["project_id"], external_id=attrs["external_id"]).exists():
            raise serializers.ValidationError(
                {
                    "external_id": "This place is already in the project!"
                }
            )

        artwork = get_artwork(attrs["external_id"])
        if not artwork:
            raise serializers.ValidationError(
                {"external_id": "Artwork not found in Art Institute API"}
            )
        attrs["title"] = artwork["title"]
        return data


class PlaceUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Place
        fields = ("notes", "visited")


class PlaceDetailSerializer(serializers.ModelSerializer):
    class Meta:
        model = Place
        fields = ("id", "external_id", "title", "notes", "visited")


class ProjectListSerializer(serializers.ModelSerializer):
    places = PlaceListSerializer(many=True, read_only=True)

    class Meta:
        model = Project
        fields = ("id", "name", "description", "start_date", "places")


class ProjectCreateSerializer(serializers.ModelSerializer):
    place_ids = serializers.ListField(
        child=serializers.IntegerField(),
        write_only=True,
        required=False,
        default=list
    )

    class Meta:
        model = Project
        fields = ("id", "name", "description", "start_date", "place_ids")

    def validate_place_ids(self, value):
        Project.validate_place_limit(len(value), serializers.ValidationError)
        return value

    def create(self, validated_data):
        place_ids = validated_data.pop("place_ids", [])
        project = Project.objects.create(**validated_data)
        if len(place_ids) != len(set(place_ids)):
            raise serializers.ValidationError(
                {
                    "external_id": "Duplicate place ids are not allowed"
                }
            )
        for external_id in place_ids:
            artwork = get_artwork(external_id)
            if not artwork:
                raise serializers.ValidationError(
                    {"place_ids": f"Artwork {external_id} do not found in Art Institute API"}
                )
            Place.objects.create(
                project=project,
                external_id=external_id,
                title=artwork["title"],
            )
        return project


class ProjectDetailSerializer(serializers.ModelSerializer):
    places = PlaceDetailSerializer(many=True, read_only=True)

    class Meta:
        model = Project
        fields = ("id", "name", "description", "start_date", "places")


class ProjectUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Project
        fields = ("name", "description", "start_date")