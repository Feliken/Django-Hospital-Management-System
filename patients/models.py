from django.db import models
from django.utils import timezone

# Create your models here.
class Patients(models.Model):
    patient_id = models.CharField( max_length=10, unique=True)
    name = models.CharField(max_length=100, unique=True)
    email = models.EmailField(unique=True)
    age = models.IntegerField()
    gender = models.CharField(max_length=10)
    phone = models.CharField(max_length=15)
    address = models.TextField()

    def __str__(self):
        return self.patient_id


class Appointment(models.Model):
    class Status(models.TextChoices):
        SCHEDULED = 'scheduled', 'Scheduled'
        COMPLETED = 'completed', 'Completed'
        CANCELLED = 'cancelled', 'Cancelled'

    patient = models.ForeignKey(
        Patients, on_delete=models.CASCADE, related_name='appointments'
    )
    scheduled_at = models.DateTimeField()
    provider = models.CharField(max_length=100)
    reason = models.CharField(max_length=255)
    status = models.CharField(
        max_length=10, choices=Status.choices, default=Status.SCHEDULED
    )

    class Meta:
        ordering = ['-scheduled_at']

    def __str__(self):
        return f'{self.patient.name} - {self.scheduled_at:%Y-%m-%d %H:%M}'


class MedicalRecord(models.Model):
    patient = models.ForeignKey(
        Patients, on_delete=models.CASCADE, related_name='medical_records'
    )
    record_date = models.DateField(default=timezone.localdate)
    diagnosis = models.CharField(max_length=255)
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ['-record_date', '-pk']

    def __str__(self):
        return f'{self.patient.name} - {self.diagnosis}'


class Prescription(models.Model):
    patient = models.ForeignKey(
        Patients, on_delete=models.CASCADE, related_name='prescriptions'
    )
    medication = models.CharField(max_length=150)
    dosage = models.CharField(max_length=100)
    prescribed_on = models.DateField(default=timezone.localdate)
    instructions = models.TextField(blank=True)

    class Meta:
        ordering = ['-prescribed_on', '-pk']

    def __str__(self):
        return f'{self.medication} for {self.patient.name}'


class Bill(models.Model):
    class Status(models.TextChoices):
        PENDING = 'pending', 'Pending'
        PAID = 'paid', 'Paid'

    patient = models.ForeignKey(
        Patients, on_delete=models.CASCADE, related_name='bills'
    )
    description = models.CharField(max_length=255)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    due_date = models.DateField()
    status = models.CharField(
        max_length=10, choices=Status.choices, default=Status.PENDING
    )

    class Meta:
        ordering = ['due_date', '-pk']

    def __str__(self):
        return f'{self.patient.name} - {self.amount} ({self.status})'

class Payment(models.Model):
    patient_name = models.CharField(max_length=100)
    phone_number = models.CharField(max_length=15)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    payment_date = models.DateTimeField(auto_now_add=True)
    transaction_id = models.CharField(max_length=100, blank=True,null=True)

    def __str__(self):
        return f'{self.patient_name} - {self.amount} ({self.transaction_id})'