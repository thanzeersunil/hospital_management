from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect,get_object_or_404
from django.contrib.auth.models import User
from django.http import HttpResponseForbidden
from django.db import transaction
from accounts.models import UserProfile
from doctors.models import Doctor, Department
from appointments.models import Appointment,MedicalRecord
from patients.models import Patient
from django.core.paginator import Paginator

@login_required
def add_doctor(request):

    if not request.user.is_superuser:
        return HttpResponseForbidden("You are not allowed to access this page")

    if request.method == "POST":
        first_name = request.POST.get("first_name")
        last_name = request.POST.get("last_name")
        username = request.POST.get("username")
        password = request.POST.get("password")
        phone = request.POST.get("phone")
        department_id = request.POST.get("department")

        if User.objects.filter(username=username).exists():
            return render(request, "doctors/add_doctor.html", {
                "error": "Username already exists",
                "departments": Department.objects.all()
            })

        if not department_id:
            return render(request, "doctors/add_doctor.html", {
                "error": "Please select a department",
                "departments": Department.objects.all()
            })

        try:
            department = Department.objects.get(id=department_id)
        except Department.DoesNotExist:
            return render(request, "doctors/add_doctor.html", {
                "error": "Invalid department",
                "departments": Department.objects.all()
            })

        try:
            with transaction.atomic():
                user = User.objects.create_user(
                    username=username,
                    password=password,
                    first_name=first_name,
                    last_name=last_name
                )

                UserProfile.objects.create(
                    user=user,
                    role="DOCTOR"
                )

                Doctor.objects.create(
                    user=user,
                    department=department,
                    phone=phone
                )

        except Exception as e:
            # optional during dev
            print("ADD DOCTOR ERROR:", e)

            return render(request, "doctors/add_doctor.html", {
                "error": "Failed to add doctor. Try again.",
                "departments": Department.objects.all()
            })

        return redirect("doctors:view_doctors")

    departments = Department.objects.all()
    return render(request, "doctors/add_doctor.html", {
        "departments": departments
    })



@login_required
def doctor_dashboard(request):
    doctor = Doctor.objects.get(user=request.user)
    appointments = Appointment.objects.filter(doctor=doctor).order_by("appointment_date")

    return render(request, "doctors/dashboard.html", {
        "appointments": appointments
    })


@login_required
def doctor_appointments(request):
    doctor = Doctor.objects.get(user=request.user)

    appointment_list = Appointment.objects.filter(
        doctor=doctor
    ).exclude(
        status="CANCELLED"
    ).order_by("appointment_date", "time_slot")

    paginator = Paginator(appointment_list, 5)  # 5 records per page
    page_number = request.GET.get("page")
    appointments = paginator.get_page(page_number)

    return render(request, "doctors/appointments.html", {
        "appointments": appointments
    })


@login_required
def view_doctors(request):
    # only admin can view doctors list
    if not request.user.is_superuser:
        return HttpResponseForbidden("Not allowed")

    doctors = Doctor.objects.all()
    return render(request, "doctors/view_doctors.html", {
        "doctors": doctors
    })

@login_required
def delete_doctor(request, doctor_id):

    # 🔒 Only admin can delete doctors
    if not request.user.is_superuser:
        return HttpResponseForbidden("Not allowed")

    doctor = get_object_or_404(Doctor, id=doctor_id)

    # Delete linked user (this deletes doctor too because of OneToOne)
    user = doctor.user
    user.delete()

    return redirect("doctors:view_doctors")


@login_required
def update_doctor(request, doctor_id):

    # 🔒 Admin-only access
    if not request.user.is_superuser:
        return HttpResponseForbidden("Not allowed")

    doctor = get_object_or_404(Doctor, id=doctor_id)
    user = doctor.user
    departments = Department.objects.all()

    if request.method == "POST":
        user.first_name = request.POST.get("first_name")
        user.last_name = request.POST.get("last_name")
        doctor.phone = request.POST.get("phone")
        department_id = request.POST.get("department")

        doctor.department = Department.objects.get(id=department_id)

        user.save()
        doctor.save()

        return redirect("doctors:view_doctors")

    return render(request, "doctors/update_doctor.html", {
        "doctor": doctor,
        "departments": departments
    })


@login_required
def view_patient_history(request, patient_id):
    doctor = Doctor.objects.get(user=request.user)
    patient = get_object_or_404(Patient, id=patient_id)

    records = MedicalRecord.objects.filter(
        patient_id=patient_id
    ).order_by("-created_at")

    return render(request, "doctors/patient_history.html", {
        "patient":patient,
        "records": records
    })