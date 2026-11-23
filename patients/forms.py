
from django import forms

from patients.models import Appointment, Bill, MedicalRecord, Patients, Prescription

class PatientForm(forms.ModelForm):
    class Meta:
        model = Patients
        fields = '__all__'

        widgets = {
            'patient_id': forms.TextInput(attrs={'class': 'form-control'}),
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'age': forms.NumberInput(attrs={'class': 'form-control'}),
            'gender': forms.TextInput(attrs={'class': 'form-control'}),
            'phone': forms.TextInput(attrs={'class': 'form-control'}),
            'address': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }


class AppointmentForm(forms.ModelForm):
    class Meta:
        model = Appointment
        fields = ['patient', 'scheduled_at', 'provider', 'reason', 'status']
        widgets = {
            'patient': forms.Select(attrs={'class': 'form-select'}),
            'scheduled_at': forms.DateTimeInput(
                attrs={'class': 'form-control', 'type': 'datetime-local'},
                format='%Y-%m-%dT%H:%M',
            ),
            'provider': forms.TextInput(attrs={'class': 'form-control'}),
            'reason': forms.TextInput(attrs={'class': 'form-control'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
        }


class MedicalRecordForm(forms.ModelForm):
    class Meta:
        model = MedicalRecord
        fields = ['patient', 'record_date', 'diagnosis', 'notes']
        widgets = {
            'patient': forms.Select(attrs={'class': 'form-select'}),
            'record_date': forms.DateInput(
                attrs={'class': 'form-control', 'type': 'date'}
            ),
            'diagnosis': forms.TextInput(attrs={'class': 'form-control'}),
            'notes': forms.Textarea(
                attrs={'class': 'form-control', 'rows': 3}
            ),
        }


class PrescriptionForm(forms.ModelForm):
    class Meta:
        model = Prescription
        fields = ['patient', 'medication', 'dosage', 'prescribed_on', 'instructions']
        widgets = {
            'patient': forms.Select(attrs={'class': 'form-select'}),
            'medication': forms.TextInput(attrs={'class': 'form-control'}),
            'dosage': forms.TextInput(attrs={'class': 'form-control'}),
            'prescribed_on': forms.DateInput(
                attrs={'class': 'form-control', 'type': 'date'}
            ),
            'instructions': forms.Textarea(
                attrs={'class': 'form-control', 'rows': 3}
            ),
        }


class BillForm(forms.ModelForm):
    class Meta:
        model = Bill
        fields = ['patient', 'description', 'amount', 'due_date']
        widgets = {
            'patient': forms.Select(attrs={'class': 'form-select'}),
            'description': forms.TextInput(attrs={'class': 'form-control'}),
            'amount': forms.NumberInput(
                attrs={'class': 'form-control', 'step': '0.01', 'min': '0'}
            ),
            'due_date': forms.DateInput(
                attrs={'class': 'form-control', 'type': 'date'}
            ),
            'status': forms.Select(attrs={'class': 'form-select'}),
        }