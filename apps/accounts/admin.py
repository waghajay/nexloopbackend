from django.contrib import admin
from .models import User, AdminProfile, StudentProfile

# Register your models here.

admin.site.register(User)
admin.site.register(AdminProfile)
admin.site.register(StudentProfile)

