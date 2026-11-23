"""
URL configuration for HospitalSystem project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.urls import include, path
from patients import views
from rest_framework.routers import DefaultRouter

router = DefaultRouter()
router.register(r'patients', views.PatientViewSet, basename='patient')
urlpatterns = [
    path('index/', views.index, name='index'),
    path('login/', views.userlogin, name='login'),
    path('profile/', views.profile, name='profile'),
    path('bookings/', views.bookings, name='bookings'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('appointments/', views.appointments, name='appointments'),
    path('medical-records/', views.medical_records, name='medical_records'),
    path('prescriptions/', views.prescriptions, name='prescriptions'),
    path('bills/', views.bills, name='bills'),
    path('bills/<int:pk>/mark-paid/', views.mark_bill_paid, name='mark_bill_paid'),
    path('add_patient/', views.add_patient, name='add_patient'),
    path('view_patient/<int:pk>/', views.view_patient, name='view_patient'),
    path('update_patient/<int:pk>/', views.update_patient, name='update_patient'),
    path('delete_patient/<int:pk>/', views.delete_patient, name='delete_patient'),
    path('', include(router.urls)),
    path('api/', include((router.urls, 'patient_api'), namespace='api')),
    path('make_payment/', views.make_payment, name='make_payment'),
]