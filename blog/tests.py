from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import BlogPost
from core.models import Course


class BlogPostTests(TestCase):
    def setUp(self):
        self.post = BlogPost.objects.create(
            title="Test AI Update",
            excerpt="Short summary",
            content="Test content",
            category="AI News",
            published_at=timezone.now(),
            is_published=True,
        )

    def test_blog_list_is_public(self):
        response = self.client.get(reverse("blog"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Test AI Update")

    def test_blog_detail_is_public(self):
        response = self.client.get(reverse("blog_detail", args=[self.post.slug]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Test AI Update")

    def test_non_staff_cannot_open_admin(self):
        get_user_model().objects.create_user(
            username="reader",
            password="Strong-Test-Password-123",
        )
        self.client.login(username="reader", password="Strong-Test-Password-123")
        response = self.client.get("/admin/")
        self.assertEqual(response.status_code, 302)

    def test_draft_and_rejected_posts_are_hidden(self):
        draft = BlogPost.objects.create(
            title="Draft post",
            excerpt="Not approved",
            content="Hidden draft",
            published_at=timezone.now(),
            is_published=True,
            approval_status="draft",
        )
        rejected = BlogPost.objects.create(
            title="Rejected post",
            excerpt="Not approved",
            content="Hidden rejected",
            published_at=timezone.now(),
            is_published=True,
            approval_status="rejected",
        )

        list_response = self.client.get(reverse("blog"))
        self.assertNotContains(list_response, draft.title)
        self.assertNotContains(list_response, rejected.title)

        detail_response = self.client.get(reverse("blog_detail", args=[draft.slug]))
        self.assertEqual(detail_response.status_code, 404)

    def test_published_course_is_public(self):
        course = Course.objects.create(
            title="PostgreSQL Administration",
            short_description="Learn production PostgreSQL.",
            overview="Database administration course.",
            price=9999,
            duration="100 hours",
            level="Advanced",
            is_published=True,
            published_at=timezone.now(),
        )
        response = self.client.get(reverse("course_detail", args=[course.slug]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, course.title)

    def test_unpublished_course_is_hidden(self):
        course = Course.objects.create(
            title="Hidden Course",
            short_description="Draft course.",
            overview="Draft overview.",
            price=100,
            is_published=False,
            published_at=timezone.now(),
        )
        response = self.client.get(reverse("course_detail", args=[course.slug]))
        self.assertEqual(response.status_code, 404)
