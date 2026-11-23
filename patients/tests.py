from unittest.mock import patch

from django.test import TestCase
from django.urls import reverse

from patients.models import (
    Appointment,
    Bill,
    MedicalRecord,
    Patients,
    Payment,
    Prescription,
)


class PatientActionTests(TestCase):
    def setUp(self):
        self.patient = Patients.objects.create(
            patient_id='PAT-001',
            name='Alex Morgan',
            email='alex@example.com',
            age=30,
            gender='Other',
            phone='555-0100',
            address='123 Main Street',
        )

    def test_update_patient(self):
        response = self.client.post(
            reverse('update_patient', args=[self.patient.pk]),
            {
                'patient_id': self.patient.patient_id,
                'name': 'Alex Updated',
                'email': self.patient.email,
                'age': self.patient.age,
                'gender': self.patient.gender,
                'phone': self.patient.phone,
                'address': self.patient.address,
            },
        )

        self.assertRedirects(response, reverse('dashboard'))
        self.patient.refresh_from_db()
        self.assertEqual(self.patient.name, 'Alex Updated')

    def test_delete_patient_requires_post(self):
        url = reverse('delete_patient', args=[self.patient.pk])

        response = self.client.get(url)
        self.assertEqual(response.status_code, 405)
        self.assertTrue(Patients.objects.filter(pk=self.patient.pk).exists())

        response = self.client.post(url)
        self.assertRedirects(response, reverse('dashboard'))
        self.assertFalse(Patients.objects.filter(pk=self.patient.pk).exists())


class HospitalRecordTests(TestCase):
    def setUp(self):
        self.patient = Patients.objects.create(
            patient_id='PAT-100',
            name='Jordan Lee',
            email='jordan@example.com',
            age=42,
            gender='Other',
            phone='555-0123',
            address='25 Clinic Road',
        )

    def test_record_pages_render_and_dashboard_counts_are_live(self):
        Appointment.objects.create(
            patient=self.patient,
            scheduled_at='2026-11-17T10:30:00Z',
            provider='Dr. Green',
            reason='Follow-up',
        )
        MedicalRecord.objects.create(
            patient=self.patient,
            diagnosis='Seasonal allergies',
        )
        Prescription.objects.create(
            patient=self.patient,
            medication='Cetirizine',
            dosage='10 mg daily',
        )
        Bill.objects.create(
            patient=self.patient,
            description='Consultation',
            amount='50.00',
            due_date='2026-11-30',
        )
        Bill.objects.create(
            patient=self.patient,
            description='Paid consultation',
            amount='25.00',
            due_date='2026-11-30',
            status=Bill.Status.PAID,
        )

        dashboard = self.client.get(reverse('dashboard'))

        self.assertEqual(dashboard.context['appointment_count'], 1)
        self.assertEqual(dashboard.context['medical_record_count'], 1)
        self.assertEqual(dashboard.context['prescription_count'], 1)
        self.assertEqual(dashboard.context['pending_bill_count'], 1)
        for route_name in (
            'appointments',
            'medical_records',
            'prescriptions',
            'bills',
        ):
            with self.subTest(route=route_name):
                self.assertEqual(self.client.get(reverse(route_name)).status_code, 200)

    def test_patient_api_returns_serialized_patients(self):
        response = self.client.get(reverse('patient-list'))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()[0]['patient_id'], self.patient.patient_id)

        no_slash_response = self.client.get('/patients/patients', follow=True)
        self.assertEqual(no_slash_response.status_code, 200)
        self.assertEqual(
            no_slash_response.json()[0]['patient_id'], self.patient.patient_id
        )

        alias_response = self.client.get(reverse('api:patient-list'))
        self.assertEqual(alias_response.status_code, 200)
        self.assertEqual(alias_response.json()[0]['patient_id'], self.patient.patient_id)

    def test_appointment_and_medical_record_forms_save(self):
        appointment_response = self.client.post(
            reverse('appointments'),
            {
                'patient': self.patient.pk,
                'scheduled_at': '2026-11-17T10:30',
                'provider': 'Dr. Green',
                'reason': 'Follow-up',
                'status': Appointment.Status.SCHEDULED,
            },
        )
        record_response = self.client.post(
            reverse('medical_records'),
            {
                'patient': self.patient.pk,
                'record_date': '2026-11-16',
                'diagnosis': 'Seasonal allergies',
                'notes': 'No complications',
            },
        )

        self.assertRedirects(appointment_response, reverse('appointments'))
        self.assertRedirects(record_response, reverse('medical_records'))
        self.assertEqual(Appointment.objects.count(), 1)
        self.assertEqual(MedicalRecord.objects.count(), 1)

    def test_prescription_and_bill_forms_save_and_bill_can_be_paid(self):
        prescription_response = self.client.post(
            reverse('prescriptions'),
            {
                'patient': self.patient.pk,
                'medication': 'Cetirizine',
                'dosage': '10 mg daily',
                'prescribed_on': '2026-11-16',
                'instructions': 'Take with water',
            },
        )
        bill_response = self.client.post(
            reverse('bills'),
            {
                'patient': self.patient.pk,
                'description': 'Consultation',
                'amount': '50.00',
                'due_date': '2026-11-30',
            },
        )

        self.assertRedirects(prescription_response, reverse('prescriptions'))
        self.assertRedirects(bill_response, reverse('bills'))
        self.assertEqual(Prescription.objects.count(), 1)
        bill = Bill.objects.get()
        self.assertEqual(bill.status, Bill.Status.PENDING)

        get_response = self.client.get(
            reverse('mark_bill_paid', args=[bill.pk])
        )
        self.assertEqual(get_response.status_code, 405)
        bill.refresh_from_db()
        self.assertEqual(bill.status, Bill.Status.PENDING)

        response = self.client.post(
            reverse('mark_bill_paid', args=[bill.pk])
        )

        self.assertRedirects(response, reverse('bills'))
        bill.refresh_from_db()
        self.assertEqual(bill.status, Bill.Status.PAID)
        self.assertFalse(Bill.objects.filter(status=Bill.Status.PENDING).exists())


class PaymentTests(TestCase):
    @patch('patients.views.MpesaClient')
    def test_make_payment_sends_integer_amount_to_mpesa(self, mpesa_client_class):
        mpesa_client_class.return_value.stk_push.return_value.checkout_request_id = (
            'checkout-123'
        )

        response = self.client.post(
            reverse('make_payment'),
            {
                'patient_name': 'Alex Morgan',
                'phone_number': '254700000000',
                'amount': '120',
            },
        )

        self.assertRedirects(response, reverse('dashboard'))
        stk_push = mpesa_client_class.return_value.stk_push
        self.assertEqual(stk_push.call_args.args[1], 120)
        self.assertIsInstance(stk_push.call_args.args[1], int)
        self.assertEqual(Payment.objects.get().transaction_id, 'checkout-123')

    @patch('patients.views.MpesaClient')
    def test_make_payment_rejects_non_integer_amount(self, mpesa_client_class):
        response = self.client.post(
            reverse('make_payment'),
            {
                'patient_name': 'Alex Morgan',
                'phone_number': '254700000000',
                'amount': '12.50',
            },
        )

        self.assertEqual(response.status_code, 400)
        self.assertContains(response, 'positive whole number', status_code=400)
        mpesa_client_class.assert_not_called()
        self.assertFalse(Payment.objects.exists())
