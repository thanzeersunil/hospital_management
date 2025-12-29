from django.urls import path
from . import views

app_name = "doctors"

urlpatterns = [
    path("add/", views.add_doctor, name="add_doctor"),
    path("dashboard/", views.doctor_dashboard, name="doctor_dashboard"),
    path("list/", views.view_doctors, name="view_doctors"),
    path("appointments/", views.doctor_appointments, name="doctor_appointments"),
    path("delete/<int:doctor_id>/", views.delete_doctor, name="delete_doctor"),
    path("update/<int:doctor_id>/", views.update_doctor, name="update_doctor"),
    path("patient-history/<int:patient_id>/",views.view_patient_history,name="view_patient_history"),
]
