from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin, UserPassesTestMixin
from django.db.models import Count
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.utils import timezone
from django.views.decorators.http import require_POST
from django.views.generic import CreateView, DeleteView, ListView, UpdateView

from .forms import CourseForm, PreferenceForm, StudentNoteForm
from .models import Course, Department, Enrollment, StudentNote, VisitLog


class CoursePermissionMixin(LoginRequiredMixin, PermissionRequiredMixin):
    raise_exception = True


class OwnerRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    def test_func(self):
        return self.get_object().student_id == self.request.user.id


def home(request):
    request.session["visit_count"] = request.session.get("visit_count", 0) + 1
    selected_department_code = request.session.get("favorite_department", "")
    selected_department = Department.objects.filter(code=selected_department_code).first()

    courses = (
        Course.objects.select_related("department", "created_by")
        .annotate(enrollment_total=Count("enrollments"))
        .order_by("department__name", "code")
    )
    if selected_department:
        courses = courses.filter(department=selected_department)

    dashboard_name = request.session.get("dashboard_name")
    if not dashboard_name:
        if request.user.is_authenticated:
            dashboard_name = request.user.get_full_name() or request.user.username
        else:
            dashboard_name = "Guest Visitor"

    preference_form = PreferenceForm(
        initial={
            "favorite_department": selected_department,
            "theme": request.COOKIES.get("theme", "classic"),
            "dashboard_name": dashboard_name,
        }
    )

    user_notes = StudentNote.objects.none()
    if request.user.is_authenticated:
        user_notes = StudentNote.objects.select_related("course").filter(student=request.user)[:4]

    context = {
        "visit_count": request.session["visit_count"],
        "last_dashboard_visit": request.COOKIES.get("last_dashboard_visit", "First visit"),
        "dashboard_name": dashboard_name,
        "courses": courses,
        "departments": Department.objects.annotate(course_total=Count("courses")).order_by("name"),
        "preference_form": preference_form,
        "selected_department": selected_department,
        "theme": request.COOKIES.get("theme", "classic"),
        "user_notes": user_notes,
        "recent_logs": VisitLog.objects.all()[:5],
        "concept_cards": [
            {
                "title": "Handling Requests & Responses",
                "summary": "The dashboard returns HTML and the status endpoint returns JSON for the same application state.",
                "evidence": "Views: home() and status_api()",
            },
            {
                "title": "Form Data Handling & Sessions",
                "summary": "The preference form stores department and display name in session and theme in cookies.",
                "evidence": "Form: PreferenceForm and view: set_preferences()",
            },
            {
                "title": "Routing, Middleware & Templating",
                "summary": "Project URLs, app URLs, reusable base template, and three custom middleware classes work together.",
                "evidence": "Files: conceptlab/urls.py, portal/urls.py, templates/base.html, portal/middleware.py",
            },
            {
                "title": "Database Integration, CRUD & ORM",
                "summary": "Course and note modules demonstrate relational models, JSONField usage, CRUD actions, and ORM queries.",
                "evidence": "Models: Course, Enrollment, StudentNote, VisitLog",
            },
            {
                "title": "Authentication & Authorization",
                "summary": "Django login/logout plus permission checks and owner checks protect write operations.",
                "evidence": "Mixins: LoginRequiredMixin, PermissionRequiredMixin, UserPassesTestMixin",
            },
            {
                "title": "Logging, Error Handling & Security",
                "summary": "Middleware records request logs, catches unexpected errors, and injects security headers into responses.",
                "evidence": "Middleware: RequestAuditMiddleware, FriendlyExceptionMiddleware, SecurityHeadersMiddleware",
            },
        ],
    }
    response = render(request, "portal/home.html", context)
    response.set_cookie("theme", request.COOKIES.get("theme", "classic"), max_age=60 * 60 * 24 * 30, samesite="Lax")
    response.set_cookie(
        "last_dashboard_visit",
        timezone.localtime().strftime("%Y-%m-%d %H:%M:%S"),
        max_age=60 * 60 * 24 * 30,
        samesite="Lax",
    )
    return response


@require_POST
def set_preferences(request):
    form = PreferenceForm(request.POST)
    if not form.is_valid():
        messages.error(request, "Please correct the preference form and try again.")
        return redirect("portal:home")

    favorite_department = form.cleaned_data["favorite_department"]
    request.session["favorite_department"] = favorite_department.code if favorite_department else ""

    dashboard_name = form.cleaned_data["dashboard_name"].strip()
    if dashboard_name:
        request.session["dashboard_name"] = dashboard_name
    elif "dashboard_name" in request.session:
        del request.session["dashboard_name"]

    response = redirect("portal:home")
    response.set_cookie("theme", form.cleaned_data["theme"], max_age=60 * 60 * 24 * 30, samesite="Lax")
    messages.success(request, "Session data and cookie preferences updated successfully.")
    return response


def status_api(request):
    return JsonResponse(
        {
            "message": "Request handled successfully",
            "authenticated": request.user.is_authenticated,
            "user": request.user.username if request.user.is_authenticated else "anonymous",
            "visit_count": request.session.get("visit_count", 0),
            "theme_cookie": request.COOKIES.get("theme", "classic"),
            "server_time": timezone.localtime().isoformat(),
        }
    )


def database_concepts(request):
    context = {
        "relational_courses": Course.objects.select_related("department").prefetch_related("enrollments__student")[:3],
        "flexible_notes": StudentNote.objects.select_related("course", "student")[:3],
        "recent_logs": VisitLog.objects.all()[:3],
    }
    return render(request, "portal/concepts.html", context)


def trigger_error(request):
    raise RuntimeError("Intentional lab error raised to demonstrate custom middleware handling.")


@login_required
@require_POST
def enroll_course(request, pk):
    course = get_object_or_404(Course, pk=pk)
    enrollment, created = Enrollment.objects.get_or_create(student=request.user, course=course)
    if not created and enrollment.status != Enrollment.ACTIVE:
        enrollment.status = Enrollment.ACTIVE
        enrollment.save(update_fields=["status"])

    if created:
        messages.success(request, f"You enrolled in {course.code} successfully.")
    else:
        messages.info(request, f"You are already enrolled in {course.code}.")
    return redirect("portal:home")


class CourseCreateView(CoursePermissionMixin, CreateView):
    model = Course
    form_class = CourseForm
    template_name = "portal/course_form.html"
    permission_required = "portal.add_course"
    success_url = reverse_lazy("portal:home")

    def form_valid(self, form):
        form.instance.created_by = self.request.user
        messages.success(self.request, "Course created successfully.")
        return super().form_valid(form)


class CourseUpdateView(CoursePermissionMixin, UpdateView):
    model = Course
    form_class = CourseForm
    template_name = "portal/course_form.html"
    permission_required = "portal.change_course"
    success_url = reverse_lazy("portal:home")

    def form_valid(self, form):
        messages.success(self.request, "Course updated successfully.")
        return super().form_valid(form)


class CourseDeleteView(CoursePermissionMixin, DeleteView):
    model = Course
    template_name = "portal/course_confirm_delete.html"
    permission_required = "portal.delete_course"
    success_url = reverse_lazy("portal:home")

    def form_valid(self, form):
        messages.success(self.request, "Course deleted successfully.")
        return super().form_valid(form)


class NoteListView(LoginRequiredMixin, ListView):
    model = StudentNote
    template_name = "portal/note_list.html"
    context_object_name = "notes"

    def get_queryset(self):
        return StudentNote.objects.select_related("course").filter(student=self.request.user)


class NoteCreateView(LoginRequiredMixin, CreateView):
    model = StudentNote
    form_class = StudentNoteForm
    template_name = "portal/note_form.html"
    success_url = reverse_lazy("portal:notes")

    def form_valid(self, form):
        form.instance.student = self.request.user
        messages.success(self.request, "Study note created successfully.")
        return super().form_valid(form)


class NoteUpdateView(OwnerRequiredMixin, UpdateView):
    model = StudentNote
    form_class = StudentNoteForm
    template_name = "portal/note_form.html"
    success_url = reverse_lazy("portal:notes")

    def form_valid(self, form):
        messages.success(self.request, "Study note updated successfully.")
        return super().form_valid(form)


class NoteDeleteView(OwnerRequiredMixin, DeleteView):
    model = StudentNote
    template_name = "portal/note_confirm_delete.html"
    success_url = reverse_lazy("portal:notes")

    def form_valid(self, form):
        messages.success(self.request, "Study note deleted successfully.")
        return super().form_valid(form)
