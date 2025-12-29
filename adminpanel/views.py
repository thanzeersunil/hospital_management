from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
from django.shortcuts import render,get_object_or_404, redirect
from patients.models import Patient, Bill
from appointments.models import MedicalRecord
from doctors.models import Department

@login_required
def admin_dashboard(request):
    if not request.user.is_superuser:
        return HttpResponseForbidden("Not allowed")
    return render(request, "adminpanel/dashboard.html")


@login_required
def view_patients(request):
    if not request.user.is_superuser:
        return HttpResponseForbidden()

    patients = Patient.objects.all()

    patient_data = []
    for p in patients:
        latest_record = MedicalRecord.objects.filter(
            patient=p
        ).order_by("-created_at").first()

        bill = None
        if latest_record:
            bill = Bill.objects.filter(medical_record=latest_record).first()

        patient_data.append({
            "patient": p,
            "record": latest_record,
            "bill": bill
        })

    return render(request, "adminpanel/view_patients.html", {
        "patient_data": patient_data
    })



@login_required
def add_bill(request, record_id):
    if not request.user.is_superuser:
        return HttpResponseForbidden("Not allowed")

    record = get_object_or_404(MedicalRecord, id=record_id)

    bill = Bill.objects.filter(medical_record=record).first()

    if request.method == "POST":
        amount = request.POST.get("amount")

        if bill:
            bill.amount = amount
            bill.save()
        else:
            Bill.objects.create(
                patient=record.patient,
                medical_record=record,
                amount=amount
            )

        return redirect("adminpanel:view_prescriptions")

    return render(request, "adminpanel/add_bill.html", {
        "record": record,
        "bill": bill
    })



@login_required
def view_bills(request):
    if not request.user.is_superuser:
        return HttpResponseForbidden()

    bills = Bill.objects.select_related("patient","medical_record")
    return render(request, "adminpanel/view_bills.html", {
        "bills": bills
    })

@login_required
def view_departments(request):
    if not request.user.is_superuser:
        return HttpResponseForbidden("Not allowed")

    departments = Department.objects.all().order_by("name")

    return render(request, "adminpanel/view_departments.html", {"departments": departments})


@login_required
def add_department(request):

    if not request.user.is_superuser:
        return HttpResponseForbidden("Not allowed")

    if request.method == "POST":
        name = request.POST.get("name")

        if name:
            Department.objects.create(name=name.strip())
            return redirect("adminpanel:view_departments")

    return render(request, "adminpanel/add_department.html")



@login_required
def delete_department(request, dept_id):

    if not request.user.is_superuser:
        return HttpResponseForbidden("Not allowed")

    department = get_object_or_404(Department, id=dept_id)

    department.delete()

    return redirect("adminpanel:view_departments")



@login_required
def view_prescriptions(request):
    if not request.user.is_superuser:
        return HttpResponseForbidden("Not allowed")

    # Medical records that do NOT yet have a bill
    records = MedicalRecord.objects.filter(
        bill__isnull=True
    ).select_related("patient", "doctor")

    return render(request, "adminpanel/view_prescriptions.html", {
        "records": records
    })


@login_required
def mark_bill_paid(request, bill_id):
    if not request.user.is_superuser:
        return HttpResponseForbidden()

    bill = get_object_or_404(Bill, id=bill_id)
    bill.status = "PAID"
    bill.save()

    return redirect("adminpanel:view_bills")