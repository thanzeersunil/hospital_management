from django.contrib.auth import authenticate, login, logout
from django.shortcuts import render, redirect
from accounts.models import UserProfile

def login_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)

            # Superuser → Admin
            if user.is_superuser:
                return redirect("adminpanel:admin_dashboard")

            # Normal users → check role
            try:
                profile = UserProfile.objects.get(user=user)
            except UserProfile.DoesNotExist:
                return render(request, "accounts/login.html", {
                    "error": "User role not assigned. Contact admin."
                })

            if profile.role == "DOCTOR":
                return redirect("doctors:doctor_dashboard")
            elif profile.role == "PATIENT":
                return redirect("patients:patient_dashboard")

        else:
            return render(request, "accounts/login.html", {
                "error": "Invalid username or password"
            })

    return render(request, "accounts/login.html")



def logout_view(request):
    logout(request)
    return redirect("login")
