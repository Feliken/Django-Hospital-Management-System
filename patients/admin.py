from django.contrib import admin

from patients.models import Patients, Payment

# Register your models here.
admin.site.register(Patients)
admin.site.register(Payment)

