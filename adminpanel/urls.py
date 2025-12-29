from django.urls import path
from . import views

app_name = "adminpanel"

urlpatterns = [
    path("dashboard/", views.admin_dashboard, name="admin_dashboard"),
    path("patients/", views.view_patients, name="view_patients"),
    path("bill/add/<int:record_id>/", views.add_bill, name="add_bill"),
    path("bills/", views.view_bills, name="view_bills"),
    path("departments/", views.view_departments, name="view_departments"),
    path("departments/add/", views.add_department, name="add_department"),
    path("departments/delete/<int:dept_id>/", views.delete_department, name="delete_department"),
    path("prescriptions/", views.view_prescriptions, name="view_prescriptions"),
    path("bill/mark-paid/<int:bill_id>/", views.mark_bill_paid, name="mark_bill_paid"),
]
