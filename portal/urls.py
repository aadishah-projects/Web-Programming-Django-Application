from django.urls import path

from . import views

app_name = "portal"

urlpatterns = [
    path("", views.home, name="home"),
    path("preferences/", views.set_preferences, name="set_preferences"),
    path("api/status/", views.status_api, name="status_api"),
    path("concepts/database/", views.database_concepts, name="database_concepts"),
    path("courses/add/", views.CourseCreateView.as_view(), name="course_add"),
    path("courses/<int:pk>/edit/", views.CourseUpdateView.as_view(), name="course_edit"),
    path("courses/<int:pk>/delete/", views.CourseDeleteView.as_view(), name="course_delete"),
    path("courses/<int:pk>/enroll/", views.enroll_course, name="course_enroll"),
    path("notes/", views.NoteListView.as_view(), name="notes"),
    path("notes/add/", views.NoteCreateView.as_view(), name="note_add"),
    path("notes/<int:pk>/edit/", views.NoteUpdateView.as_view(), name="note_edit"),
    path("notes/<int:pk>/delete/", views.NoteDeleteView.as_view(), name="note_delete"),
    path("cause-error/", views.trigger_error, name="cause_error"),
]
