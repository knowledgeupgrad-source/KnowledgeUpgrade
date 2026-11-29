from datetime import timedelta

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Course


class CourseVisibilityTests(TestCase):
    def test_future_and_no_end_date_courses_are_visible(self):
        Course.objects.create(title="Future course", short_description="Visible", published_at=timezone.now(), end_date=timezone.localdate() + timedelta(days=1))
        Course.objects.create(title="Always visible course", short_description="Visible", published_at=timezone.now(), end_date=None)

        response = self.client.get(reverse("services"))
        self.assertContains(response, "Future course")
        self.assertContains(response, "Always visible course")

    def test_expired_course_is_hidden(self):
        course = Course.objects.create(title="Expired course", short_description="Hidden", published_at=timezone.now(), end_date=timezone.localdate() - timedelta(days=1))

        list_response = self.client.get(reverse("services"))
        self.assertNotContains(list_response, course.title)

        detail_response = self.client.get(reverse("course_detail", args=[course.slug]))
        self.assertEqual(detail_response.status_code, 404)
