from django.urls import path
from . import views

app_name = "patients"   

urlpatterns = [
    path("register/", views.patient_register, name="patient_register"),
    path("dashboard/", views.patient_dashboard, name="patient_dashboard"),
    path("medical-history/", views.medical_history, name="medical_history"),
    path("billing/", views.billing, name="billing"),
    path("resources/", views.health_resources, name="health_resources"),
    path("billing/pay/<int:bill_id>/", views.payment_page, name="payment_page"),

    path("about/", views.about, name="about"),
    path("departments/", views.departments, name="departments"),
    path("services/", views.services, name="services"),
    path("contact/", views.contact, name="contact"),
    path("list_all_doctors/", views.list_all_doctors, name="list_all_doctors"),
]
