from django.db import models


class Project(models.Model):
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)
    start_date = models.DateField(blank=True, null=True)

    @staticmethod
    def validate_place_limit(places_count, error_to_raise):
        if places_count > 10:
            raise error_to_raise(
                {"external_id": "Project can have maximum 10 places."}
            )
        elif places_count < 1:
            raise error_to_raise(
                {"external_id": "Project has to have minimum 1 place."}
            )

    def __str__(self):
        return self.name


class Place(models.Model):
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name="places")
    external_id = models.IntegerField(unique=True)
    title = models.CharField(max_length=255)
    notes = models.TextField(blank=True, default="")
    visited = models.BooleanField(default=False)

    def __str__(self):
        return self.title
