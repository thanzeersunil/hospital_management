from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from doctors.models import Doctor, Department
from patients.models import Patient
from appointments.models import Appointment,MedicalRecord
from datetime import date,timedelta
from django.contrib import messages
from datetime import date, timedelta
from django.http import HttpResponseForbidden

@login_required
def book_appointment(request):
    patient = Patient.objects.get(user=request.user)
    departments = Department.objects.all()
    doctors = Doctor.objects.none()

    today = date.today()
    max_date = today + timedelta(days=5)

    selected_department = None

    if request.method == "POST":

        # STEP 1: Load doctors
        if request.POST.get("action") == "load_doctors":
            selected_department = request.POST.get("department")
            doctors = Doctor.objects.filter(department_id=selected_department)

        # STEP 2: Book appointment
        elif request.POST.get("action") == "book":
            selected_department = request.POST.get("department")
            doctors = Doctor.objects.filter(department_id=selected_department)

            doctor_id = request.POST.get("doctor")
            appointment_date_str = request.POST.get("appointment_date")
            time_slot = request.POST.get("time_slot")

            # Convert string → date
            appointment_date = date.fromisoformat(appointment_date_str)

            # 🔒 SERVER-SIDE DATE VALIDATION
            if appointment_date < today or appointment_date > max_date:
                messages.error(
                    request,
                    "Appointments can be booked only from today up to 5 days ahead."
                )
            else:
                doctor = Doctor.objects.get(id=doctor_id)

                Appointment.objects.create(
                    patient=patient,
                    doctor=doctor,
                    appointment_date=appointment_date,
                    time_slot=time_slot
                )

                return redirect("appointments:my_appointments")

    return render(request, "appointments/book_appointment.html", {
        "departments": departments,
        "doctors": doctors,
        "selected_department": selected_department,
        "today": today,
        "max_date": max_date
    })



@login_required
def my_appointments(request):
    patient = Patient.objects.get(user=request.user)
    appointments = Appointment.objects.filter(patient=patient).order_by("-appointment_date")

    return render(request, "appointments/my_appointments.html", {
        "appointments": appointments
    })


@login_required
def add_medical_record(request):
    doctor = Doctor.objects.get(user=request.user)

    appointments = Appointment.objects.filter(
        doctor=doctor,
        status="BOOKED"
    )

    if request.method == "POST":
        appointment_id = request.POST.get("appointment")
        diagnosis = request.POST.get("diagnosis")
        prescription = request.POST.get("prescription")

        appointment = Appointment.objects.get(id=appointment_id)

        MedicalRecord.objects.create(
            doctor=doctor,
            patient=appointment.patient,
            diagnosis=diagnosis,
            prescription=prescription
        )

        appointment.status = "COMPLETED"
        appointment.save()

        return redirect("doctors:doctor_dashboard")

    return render(request, "appointments/add_medical_record.html", {
        "appointments": appointments
    })


@login_required
def cancel_appointment(request, appointment_id):
    patient = Patient.objects.get(user=request.user)

    appointment = get_object_or_404(
        Appointment,
        id=appointment_id,
        patient=patient
    )

    if appointment.status != "BOOKED":
        return HttpResponseForbidden("Cannot cancel this appointment")

    appointment.status = "CANCELLED"
    appointment.save()

    return redirect("appointments:my_appointments")



@login_required
def reschedule_appointment(request, appointment_id):
    patient = Patient.objects.get(user=request.user)
    appointment = get_object_or_404(
        Appointment,
        id=appointment_id,
        patient=patient,
        status="BOOKED"
    )

    today = date.today()
    max_date = today + timedelta(days=5)

    if request.method == "POST":
        new_date = date.fromisoformat(request.POST.get("appointment_date"))
        new_time_slot = request.POST.get("time_slot")

        if new_date < today or new_date > max_date:
            messages.error(request, "Invalid date selected")
        else:
            appointment.appointment_date = new_date
            appointment.time_slot = new_time_slot
            appointment.save()

            return redirect("appointments:my_appointments")

    return render(request, "appointments/reschedule.html", {
        "appointment": appointment,
        "today": today,
        "max_date": max_date
    })