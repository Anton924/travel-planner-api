from unittest.mock import patch

from django.test import TestCase
from rest_framework import status
from rest_framework.test import APIClient

from trip.models import Project, Place

MOCK_ARTWORKS = {
    27992: {"id": 27992, "title": "A Sunday on La Grande Jatte"},
    28560: {"id": 28560, "title": "American Gothic"},
    111628: {"id": 111628, "title": "Nighthawks"},
    129884: {"id": 129884, "title": "Starry Night"},
    24645: {"id": 24645, "title": "The Great Wave"},
}


def mock_get_artwork(external_id):
    return MOCK_ARTWORKS.get(external_id)


class ProjectTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.url = "/api/trip/projects/"

    def test_create_project_without_places(self):
        response = self.client.post(self.url, {"name": "Chicago Trip"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["name"], "Chicago Trip")

    def test_create_project_without_name_returns_400(self):
        response = self.client.post(self.url, {"description": "No name"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    @patch("trip.serializers.get_artwork", side_effect=mock_get_artwork)
    def test_create_project_with_places(self, mock):
        response = self.client.post(self.url, {
            "name": "Chicago Trip",
            "place_ids": [27992, 28560]
        }, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Place.objects.count(), 2)

    @patch("trip.serializers.get_artwork", side_effect=mock_get_artwork)
    def test_create_project_with_more_than_10_places_returns_400(self, mock):
        response = self.client.post(self.url, {
            "name": "Too Many",
            "place_ids": [27992, 28560, 111628, 129884, 24645,
                          27992, 28560, 111628, 129884, 24645, 27992]
        }, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    @patch("trip.serializers.get_artwork", return_value=None)
    def test_create_project_with_invalid_artwork_returns_400(self, mock):
        response = self.client.post(self.url, {
            "name": "Bad Trip",
            "place_ids": [999999999]
        }, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_list_projects(self):
        Project.objects.create(name="Trip 1")
        Project.objects.create(name="Trip 2")
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)

    def test_retrieve_project_contains_places(self):
        project = Project.objects.create(name="Trip 1")
        response = self.client.get(f"{self.url}{project.id}/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("places", response.data)

    def test_update_project(self):
        project = Project.objects.create(name="Old Name")
        response = self.client.patch(
            f"{self.url}{project.id}/",
            {"name": "New Name"},
            format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        project.refresh_from_db()
        self.assertEqual(project.name, "New Name")

    def test_delete_project(self):
        project = Project.objects.create(name="Trip")
        response = self.client.delete(f"{self.url}{project.id}/")
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)

    def test_delete_project_with_visited_place_returns_400(self):
        project = Project.objects.create(name="Trip")
        Place.objects.create(
            project=project, external_id=27992, title="Test", visited=True
        )
        response = self.client.delete(f"{self.url}{project.id}/")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class PlaceTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.project = Project.objects.create(name="Test Project")
        self.url = f"/api/trip/projects/{self.project.id}/places/"

    @patch("trip.serializers.get_artwork", side_effect=mock_get_artwork)
    def test_add_place_to_project(self, mock):
        response = self.client.post(self.url, {"external_id": 27992}, format="json")
        print(response.data)  # додай це
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    @patch("trip.serializers.get_artwork", return_value=None)
    def test_add_invalid_place_returns_400(self, mock):
        response = self.client.post(self.url, {"external_id": 999999999}, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    @patch("trip.serializers.get_artwork", side_effect=mock_get_artwork)
    def test_add_place_when_limit_reached_returns_400(self, mock):
        for i in range(10):
            Place.objects.create(
                project=self.project,
                external_id=i + 1,
                title=f"Artwork {i}"
            )
        response = self.client.post(self.url, {"external_id": 27992}, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_list_places_for_project(self):
        Place.objects.create(project=self.project, external_id=27992, title="Test")
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_retrieve_place_contains_notes(self):
        place = Place.objects.create(
            project=self.project, external_id=27992, title="Test"
        )
        response = self.client.get(f"{self.url}{place.id}/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("notes", response.data)

    def test_update_place_notes(self):
        place = Place.objects.create(
            project=self.project, external_id=27992, title="Test"
        )
        response = self.client.patch(
            f"{self.url}{place.id}/",
            {"notes": "Чудова картина"},
            format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        place.refresh_from_db()
        self.assertEqual(place.notes, "Чудова картина")

    def test_mark_place_as_visited(self):
        place = Place.objects.create(
            project=self.project, external_id=27992, title="Test"
        )
        response = self.client.patch(
            f"{self.url}{place.id}/",
            {"visited": True},
            format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        place.refresh_from_db()
        self.assertTrue(place.visited)