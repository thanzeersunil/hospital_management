from django.shortcuts import render, redirect,get_object_or_404
from django.contrib.auth.models import User
from django.db import transaction
from accounts.models import UserProfile
from patients.models import Patient
from appointments.models import MedicalRecord
from django.contrib.auth.decorators import login_required
from .models import Patient,Bill
from doctors.models import Doctor

def patient_register(request):
    if request.method == "POST":
        first_name = request.POST.get("first_name")
        last_name = request.POST.get("last_name")
        email = request.POST.get("email")
        username = request.POST.get("username")
        password = request.POST.get("password")
        phone = request.POST.get("phone")
        address = request.POST.get("address")
        dob = request.POST.get("date_of_birth")
        gender = request.POST.get("gender")

        # Username check
        if User.objects.filter(username=username).exists():
            return render(request, "patients/patient_register.html", {
                "error": "Username already exists"
            })

        # Email check (recommended)
        if User.objects.filter(email=email).exists():
            return render(request, "patients/patient_register.html", {
                "error": "Email already exists"
            })

        try:
            with transaction.atomic():
                user = User.objects.create_user(
                    username=username,
                    password=password,
                    first_name=first_name,
                    last_name=last_name,
                    email=email
                )

                UserProfile.objects.create(
                    user=user,
                    role="PATIENT"
                )

                Patient.objects.create(
                    user=user,
                    phone=phone,
                    address=address,
                    date_of_birth=dob,
                    gender=gender
                )

        except Exception:
            return render(request, "patients/patient_register.html", {
                "error": "Registration failed. Please try again."
            })

        return redirect("login")

    return render(request, "patients/patient_register.html")


@login_required
def patient_dashboard(request):
    return render(request, "patients/dashboard.html")



@login_required
def medical_history(request):
    patient = Patient.objects.get(user=request.user)
    records = MedicalRecord.objects.filter(patient=patient)

    return render(request, "patients/medical_history.html", {
        "records": records
    })



@login_required
def billing(request):
    patient = Patient.objects.get(user=request.user)
    bills = Bill.objects.filter(patient=patient)

    return render(request, "patients/billing.html", {
        "bills": bills
    })


def health_resources(request):
    return render(request, "patients/health_resources.html")


@login_required
def payment_page(request, bill_id):
    bill = get_object_or_404(Bill, id=bill_id, patient__user=request.user)

    if bill.status == "PAID":
        return redirect("patients:billing")

    if request.method == "POST":
        # Dummy success
        bill.status = "PAID"
        bill.save()
        return redirect("patients:billing")

    return render(request, "patients/payment.html", {
        "bill": bill
    })

@login_required
def about(request):
    return render(request, "patients/others/about.html")

@login_required
def departments(request):
    return render(request, "patients/others/departments.html")

@login_required
def services(request):
    return render(request, "patients/others/services.html")

@login_required
def contact(request):
    return render(request, "patients/others/contact.html")

@login_required
def list_all_doctors(request):
    doctors = Doctor.objects.select_related("user", "department")
    return render(request, "patients/others/list_all_doctors.html", {
        "doctors": doctors
    })