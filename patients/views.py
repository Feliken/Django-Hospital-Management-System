
from django.contrib import messages
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST
from django.contrib.auth import authenticate, login
from django.contrib.auth.forms import UserCreationForm
from patients.forms import (
    AppointmentForm,
    BillForm,
    MedicalRecordForm,
    PatientForm,
    PrescriptionForm,
)
from patients.models import Appointment, Bill, MedicalRecord, Patients, Payment, Prescription
from patients.serializers import PatientSerializer
from rest_framework import viewsets
from rest_framework.permissions import AllowAny
from django_daraja.mpesa.core import MpesaClient

# Create your views here.
def index(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            return redirect('dashboard')
    else:
        form = UserCreationForm()
    return render(request, 'index.html', {'form': form})


def userlogin(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('dashboard')
        else:
            return render(request, 'login.html', {'error': 'Invalid username or password'})
    return render(request, 'login.html')


def profile(request):
    return render(request, 'profile.html')


def bookings(request):
    return redirect('appointments')


def dashboard(request):
    patients = Patients.objects.all()
    return render(request, 'dashboard.html', {
        'patients': patients,
        'appointment_count': Appointment.objects.count(),
        'medical_record_count': MedicalRecord.objects.count(),
        'prescription_count': Prescription.objects.count(),
        'pending_bill_count': Bill.objects.filter(
            status=Bill.Status.PENDING
        ).count(),
    })


def _manage_records(
    request, title, form_class, queryset, columns, route_name,
    row_action_label=None, row_action_url_name=None,
):
    if request.method == 'POST':
        form = form_class(request.POST)
        if form.is_valid():
            form.save()
            return redirect(route_name)
    else:
        form = form_class()

    rows = [
        {
            'id': record.pk,
            'values': [display(record) for _, display in columns],
        }
        for record in queryset
    ]
    return render(request, 'manage_records.html', {
        'title': title,
        'form': form,
        'headers': [label for label, _ in columns],
        'column_count': len(columns) + (1 if row_action_label else 0),
        'rows': rows,
        'row_action_label': row_action_label,
        'row_action_url_name': row_action_url_name,
    })


def appointments(request):
    return _manage_records(
        request,
        'Appointments',
        AppointmentForm,
        Appointment.objects.select_related('patient'),
        [
            ('Patient', lambda appointment: appointment.patient.name),
            ('Date and time', lambda appointment: appointment.scheduled_at),
            ('Provider', lambda appointment: appointment.provider),
            ('Reason', lambda appointment: appointment.reason),
            ('Status', lambda appointment: appointment.get_status_display()),
        ],
        'appointments',
    )


def medical_records(request):
    return _manage_records(
        request,
        'Medical Records',
        MedicalRecordForm,
        MedicalRecord.objects.select_related('patient'),
        [
            ('Patient', lambda record: record.patient.name),
            ('Date', lambda record: record.record_date),
            ('Diagnosis', lambda record: record.diagnosis),
            ('Notes', lambda record: record.notes),
        ],
        'medical_records',
    )


def prescriptions(request):
    return _manage_records(
        request,
        'Prescriptions',
        PrescriptionForm,
        Prescription.objects.select_related('patient'),
        [
            ('Patient', lambda prescription: prescription.patient.name),
            ('Medication', lambda prescription: prescription.medication),
            ('Dosage', lambda prescription: prescription.dosage),
            ('Date', lambda prescription: prescription.prescribed_on),
            ('Instructions', lambda prescription: prescription.instructions),
        ],
        'prescriptions',
    )


def bills(request):
    return _manage_records(
        request,
        'Pending Bills',
        BillForm,
        Bill.objects.filter(status=Bill.Status.PENDING).select_related('patient'),
        [
            ('Patient', lambda bill: bill.patient.name),
            ('Description', lambda bill: bill.description),
            ('Amount', lambda bill: bill.amount),
            ('Due date', lambda bill: bill.due_date),
            ('Status', lambda bill: bill.get_status_display()),
        ],
        'bills',
        row_action_label='Mark paid',
        row_action_url_name='mark_bill_paid',
    )


@require_POST
def mark_bill_paid(request, pk):
    bill = get_object_or_404(Bill, pk=pk)
    bill.status = Bill.Status.PAID
    bill.save(update_fields=['status'])
    return redirect('bills')


def add_patient(request):
    if request.method == 'POST':
        form = PatientForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('dashboard')
    else:
        form = PatientForm()
    return render(request, 'add_patient.html', {'form': form})


def view_patient(request, pk):
    patient = get_object_or_404(Patients, pk=pk)
    return render(request, 'view_patient.html', {
        'patient': patient
    })


def update_patient(request, pk):
    patient = get_object_or_404(Patients, pk=pk)
    if request.method == 'POST':
        form = PatientForm(request.POST, instance=patient)
        if form.is_valid():
            form.save()
            return redirect('dashboard')
    else:
        form = PatientForm(instance=patient)
    return render(request, 'add_patient.html', {
        'form': form,
        'patient': patient,
    })


@require_POST
def delete_patient(request, pk):
    patient = get_object_or_404(Patients, pk=pk)
    patient.delete()
    return redirect('dashboard')

class PatientViewSet(viewsets.ModelViewSet):
    queryset = Patients.objects.all()
    serializer_class = PatientSerializer
    permission_classes = [AllowAny]  # Adjust permissions as needed


def make_payment(request):
    if request.method == 'POST':
        patient_name = request.POST.get('patient_name')
        phone_number = request.POST.get('phone_number')
        try:
            amount = int(request.POST.get('amount', ''))
        except (TypeError, ValueError):
            amount = 0

        if amount <= 0:
            return render(request, 'make_payment.html', {
                'error': 'Amount must be a positive whole number.',
            }, status=400)

        payment = Payment.objects.create(
            patient_name=patient_name,
            phone_number=phone_number,
            amount=amount
        )
        cl = MpesaClient()
        account_reference = "Hospital Payment"
        transaction_desc = "Payment for hospital services"
        callback_url = "https://darajambili.herokuapp.com/express-payment"
        response = cl.stk_push(phone_number, amount, account_reference, transaction_desc, callback_url)
        payment.transaction_id = response.checkout_request_id
        payment.save()
        messages.success(request, f"STK Push Payment initiated successfully. Please complete the payment on your phone.")

        return redirect('dashboard')

    return render(request, 'make_payment.html')
