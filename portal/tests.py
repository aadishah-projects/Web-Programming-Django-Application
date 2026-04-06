from django.contrib.auth.models import Permission, User
from django.test import TestCase
from django.urls import reverse

from .models import Course, Department, StudentNote


class PortalViewsTestCase(TestCase):
    def setUp(self):
        self.department = Department.objects.create(
            name="Computer Engineering",
            code="BCT",
            description="Primary department used in the AKS lab portal tests.",
        )
        self.faculty = User.objects.create_user(username="faculty", password="faculty123")
        self.faculty.user_permissions.add(Permission.objects.get(codename="add_course"))
        self.faculty.user_permissions.add(Permission.objects.get(codename="change_course"))
        self.faculty.user_permissions.add(Permission.objects.get(codename="delete_course"))
        self.student = User.objects.create_user(
            username="aditya",
            password="aditya123",
            first_name="Aditya",
            last_name="Kumar Shah",
        )
        self.course = Course.objects.create(
            department=self.department,
            title="Django Systems Lab",
            code="BCT451",
            description="Testing course for requests, middleware, and CRUD behaviour.",
            credits=3,
            created_by=self.faculty,
            tags=["orm", "crud"],
        )

    def test_home_page_sets_session_counter(self):
        response = self.client.get(reverse("portal:home"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.client.session["visit_count"], 1)

    def test_status_api_returns_json_response(self):
        response = self.client.get(reverse("portal:status_api"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["message"], "Request handled successfully")

    def test_security_headers_are_added(self):
        response = self.client.get(reverse("portal:home"))
        self.assertEqual(response["X-Content-Type-Options"], "nosniff")
        self.assertEqual(response["Referrer-Policy"], "same-origin")

    def test_student_cannot_access_course_create_view(self):
        self.client.login(username="aditya", password="aditya123")
        response = self.client.get(reverse("portal:course_add"))
        self.assertEqual(response.status_code, 403)

    def test_logged_in_user_can_create_note(self):
        self.client.login(username="aditya", password="aditya123")
        response = self.client.post(
            reverse("portal:note_add"),
            {
                "course": self.course.pk,
                "title": "Revision Checklist",
                "content": "Review middleware and session handling before lab submission.",
                "priority": "high",
                "study_mode": "lab-practice",
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(StudentNote.objects.count(), 1)
