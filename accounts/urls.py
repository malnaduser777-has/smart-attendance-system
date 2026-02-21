from django.urls import path
from . import views

urlpatterns = [
    # ========= AUTH =========
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),

    # ========= TEACHER =========
    path("teacher/dashboard/", views.teacher_dashboard, name="teacher_dashboard"),
    path("teacher/generate-qr/", views.generate_qr, name="generate_qr"),

    # ========= STUDENT =========
    path("student/dashboard/", views.student_dashboard, name="student_dashboard"),
    path("student/scan-qr/", views.scan_qr, name="scan_qr"),
]
