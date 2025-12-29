from django.urls import path
from . import views

app_name = "appointments"  

urlpatterns = [
    path("book/", views.book_appointment, name="book_appointment"),
    path("my/", views.my_appointments, name="my_appointments"),
    path("add-record/", views.add_medical_record, name="add_medical_record"),
    path("cancel/<int:appointment_id>/", views.cancel_appointment, name="cancel_appointment"),
    path("reschedule/<int:appointment_id>/", views.reschedule_appointment, name="reschedule_appointment"),

]