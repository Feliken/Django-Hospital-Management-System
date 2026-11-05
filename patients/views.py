from django.shortcuts import render

# Create your views here.
def index(request):
    return render(request, 'index.html')

def login(request):
    return render(request, 'login.html')

def profile(request):
    return render(request, 'profile.html')

def bookings(request):
    return render(request, 'bookings.html')

def dashboard(request):
    return render(request, 'dashboard.html')
