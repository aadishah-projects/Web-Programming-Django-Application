from django.contrib import admin

from .models import Course, Department, Enrollment, StudentNote, VisitLog


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ("code", "name")
    search_fields = ("code", "name")


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ("code", "title", "department", "credits", "created_by")
    list_filter = ("department",)
    search_fields = ("code", "title")


@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ("student", "course", "status", "enrolled_on")
    list_filter = ("status", "course__department")


@admin.register(StudentNote)
class StudentNoteAdmin(admin.ModelAdmin):
    list_display = ("title", "student", "course", "priority", "updated_at")
    list_filter = ("priority", "course__department")
    search_fields = ("title", "student__username", "course__code")


@admin.register(VisitLog)
class VisitLogAdmin(admin.ModelAdmin):
    list_display = ("method", "path", "username", "status_code", "duration_ms", "created_at")
    list_filter = ("method", "status_code")
    search_fields = ("path", "username")
