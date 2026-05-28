from django.db import models


class Project(models.Model):
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)
    start_date = models.DateField(blank=True, null=True)

    def __str__(self):
        return self.name


class Places(models.Model):
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name="places")
    external_id = models.IntegerField()
    title = models.CharField(max_length=255)
    notes = models.TextField(blank=True, default="")
    visited = models.BooleanField(default=False)

    def __str__(self):
        return self.title
