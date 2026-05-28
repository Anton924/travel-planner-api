from rest_framework import serializers

from trip.models import Project, Place


class PlaceListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Place
        fields = ("id", "external_id", "title", "visited")


class PlaceCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Place
        fields = ("id", "external_id", "title", "notes", "visited")

        #TODO: external id...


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
        if len(value) > 10:
            raise serializers.ValidationError("Project can have maximum 10 places")
        return value

    def create(self, validated_data):
        place_ids = validated_data.pop("place_ids", [])
        project = Project.objects.create(**validated_data)
        for external_id in place_ids:
            Place.objects.create(
                project=project,
                external_id=external_id,
                title=f"Artwork {external_id}",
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