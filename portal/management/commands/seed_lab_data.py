from django.contrib.auth.models import Group, Permission, User
from django.core.management.base import BaseCommand

from portal.models import Course, Department, Enrollment, StudentNote


class Command(BaseCommand):
    help = "Seed demo data for the Django ConceptLab Portal."

    def handle(self, *args, **options):
        faculty_group, _ = Group.objects.get_or_create(name="Faculty")
        for codename in ["add_course", "change_course", "delete_course", "view_course"]:
            faculty_group.permissions.add(Permission.objects.get(codename=codename))

        faculty, _ = User.objects.get_or_create(
            username="faculty",
            defaults={
                "first_name": "Faculty",
                "last_name": "Guide",
                "email": "faculty@example.com",
                "is_staff": True,
            },
        )
        faculty.set_password("faculty123")
        faculty.is_staff = True
        faculty.save()
        faculty.groups.add(faculty_group)

        student, _ = User.objects.get_or_create(
            username="aditya",
            defaults={
                "first_name": "Aditya",
                "last_name": "Kumar Shah",
                "email": "aditya@example.com",
            },
        )
        student.set_password("aditya123")
        student.save()

        bct, _ = Department.objects.get_or_create(
            code="BCT",
            defaults={
                "name": "Computer Engineering",
                "description": "Primary engineering stream used to group Django and software lab courses.",
            },
        )
        mds, _ = Department.objects.get_or_create(
            code="MDS",
            defaults={
                "name": "Management and Digital Systems",
                "description": "Support department used for security and interface-related course examples.",
            },
        )
        nws, _ = Department.objects.get_or_create(
            code="NWS",
            defaults={
                "name": "Network Systems",
                "description": "Secondary branch used to illustrate relational filtering and course variety.",
            },
        )

        django_lab, _ = Course.objects.update_or_create(
            code="BCT451",
            defaults={
                "department": bct,
                "title": "Request and Response Handling",
                "description": "Demonstrates HTML responses, JSON responses, and URL-to-view request processing.",
                "credits": 3,
                "created_by": faculty,
                "tags": ["requests", "responses", "json"],
            },
        )
        session_lab, _ = Course.objects.update_or_create(
            code="BCT452",
            defaults={
                "department": bct,
                "title": "Forms, Sessions and Cookies",
                "description": "Used to demonstrate form processing, session persistence, and cookie-based theme storage.",
                "credits": 3,
                "created_by": faculty,
                "tags": ["forms", "sessions", "cookies"],
            },
        )
        routing_lab, _ = Course.objects.update_or_create(
            code="BCT453",
            defaults={
                "department": bct,
                "title": "Routing, Middleware and Templates",
                "description": "Illustrates URL configuration, template inheritance, middleware flow, and shared layouts.",
                "credits": 3,
                "created_by": faculty,
                "tags": ["routing", "middleware", "templates"],
            },
        )
        data_lab, _ = Course.objects.update_or_create(
            code="BCT454",
            defaults={
                "department": nws,
                "title": "ORM, CRUD and Data Integration",
                "description": "Combines relational models, JSONField examples, CRUD operations, and ORM queries.",
                "credits": 3,
                "created_by": faculty,
                "tags": ["orm", "crud", "jsonfield"],
            },
        )
        security_lab, _ = Course.objects.update_or_create(
            code="MDS210",
            defaults={
                "department": mds,
                "title": "Authentication and Security Controls",
                "description": "Demonstrates login, authorization, request logging, error handling, and security headers.",
                "credits": 2,
                "created_by": faculty,
                "tags": ["auth", "security", "middleware"],
            },
        )

        Course.objects.filter(code__in=["BCT462", "NWS305"]).exclude(code__in=["BCT452", "BCT454"]).delete()

        Enrollment.objects.get_or_create(student=student, course=django_lab)
        StudentNote.objects.get_or_create(
            student=student,
            course=django_lab,
            title="Teacher requirement checklist",
            defaults={
                "content": "Show requests and responses, explain MVT flow, include screenshots, and highlight middleware evidence.",
                "priority": "high",
                "extra_data": {"study_mode": "lab-practice", "saved_from": "seed_command"},
            },
        )
        StudentNote.objects.get_or_create(
            student=student,
            course=security_lab,
            title="Security demonstration note",
            defaults={
                "content": "Mention login, authorization checks, error handling middleware, and response security headers in the report.",
                "priority": "medium",
                "extra_data": {"study_mode": "solo-review", "saved_from": "seed_command"},
            },
        )

        self.stdout.write(self.style.SUCCESS("Seed data ready."))
        self.stdout.write("Faculty login: faculty / faculty123")
        self.stdout.write("Student login: aditya / aditya123")
        self.stdout.write(
            f"Courses available: {django_lab.code}, {session_lab.code}, {routing_lab.code}, {data_lab.code}, {security_lab.code}"
        )
