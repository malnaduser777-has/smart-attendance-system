from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import Group
from django.http import HttpResponse
from django.contrib import messages
from django.utils import timezone
from .models import CustomUser

import qrcode
from io import BytesIO
import cv2
import numpy as np
from PIL import Image

from .models import Attendance


def login_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)

            # ADMIN
            if user.is_superuser:
                return redirect("/admin/")

            # TEACHER
            elif user.groups.filter(name="Teacher").exists():
                return redirect("teacher_dashboard")

            # STUDENT
            elif user.groups.filter(name="Student").exists():
                return redirect("student_dashboard")

            else:
                messages.error(request, "User has no role assigned")
                return redirect("login")

        else:
            messages.error(request, "Invalid username or password")

    return render(request, "login.html")


def logout_view(request):
    logout(request)
    return redirect("login")


from django.utils import timezone
from .models import Attendance

@login_required
def teacher_dashboard(request):
    today = timezone.now().date()

    attendance_count = Attendance.objects.filter(
        teacher=request.user,
        date=today
    ).count()

    return render(request, "teacher_dashboard.html", {
        "attendance_count": attendance_count
    })


from django.contrib.auth.decorators import login_required
from django.utils import timezone
from .models import Attendance

@login_required
def student_dashboard(request):

    # Get all attendance records of this student
    attendance_records = Attendance.objects.filter(student=request.user)

    total_attended = attendance_records.count()

    # OPTIONAL: if you want to define total classes conducted
    total_classes = Attendance.objects.values('date', 'teacher').distinct().count()

    if total_classes > 0:
        percentage = round((total_attended / total_classes) * 100, 2)
    else:
        percentage = 0

    context = {
        "attendance_records": attendance_records,
        "total_attended": total_attended,
        "percentage": percentage,
    }

    return render(request, "student_dashboard.html", context)


import qrcode
import json
from django.utils import timezone
from datetime import timedelta
from django.http import HttpResponse
from io import BytesIO

@login_required
def generate_qr(request):
    qr_string = request.user.username

    qr = qrcode.make(qr_string)
    buffer = BytesIO()
    qr.save(buffer, format="PNG")

    return HttpResponse(buffer.getvalue(), content_type="image/png")



from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.utils import timezone
from .models import Attendance, CustomUser
import cv2
import numpy as np
from PIL import Image


@login_required
def scan_qr(request):
    if request.method == "POST":

        qr_image = request.FILES.get("qr_image")

        if not qr_image:
            print("No file received")
            return redirect("scan_qr")

        # Decode QR
        image = Image.open(qr_image).convert("RGB")
        open_cv_image = np.array(image)
        open_cv_image = open_cv_image[:, :, ::-1].copy()

        detector = cv2.QRCodeDetector()
        data, bbox, _ = detector.detectAndDecode(open_cv_image)

        print("QR DATA:", data)   # DEBUG LINE

        if not data:
            print("QR NOT DECODED")
            return redirect("scan_qr")

        # EXPECT FORMAT: teacher_username
        teacher_username = data.strip()

        try:
            teacher_user = CustomUser.objects.get(username=teacher_username)
        except CustomUser.DoesNotExist:
            print("Teacher not found")
            return redirect("scan_qr")

        today = timezone.now().date()

        already_marked = Attendance.objects.filter(
            student=request.user,
            teacher=teacher_user,
            date=today
        ).exists()

        if already_marked:
            print("Already marked today")
            return redirect("student_dashboard")

        Attendance.objects.create(
            student=request.user,
            teacher=teacher_user,
            date=today
        )

        print("Attendance Created Successfully")

        return redirect("/student/dashboard/?success=1")

    return render(request, "scan_qr.html")



        