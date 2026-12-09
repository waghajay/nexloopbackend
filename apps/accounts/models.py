from apps.colleges.models import College
from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin
from django.db import models
from django.utils import timezone

from .managers import UserManager


class User(AbstractBaseUser, PermissionsMixin):
    email = models.EmailField(unique=True)
    first_name = models.CharField(max_length=150)
    last_name = models.CharField(max_length=150)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    date_joined = models.DateTimeField(default=timezone.now)

    ROLE_CHOICES = [
        ("student", "Student"),
        ("admin", "Admin"),
    ]
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default="student")

    objects = UserManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["first_name", "last_name"]

    class Meta:
        db_table = "users"

    def __str__(self):
        return self.email



class StudentProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="student_profile")
    
    mobile_number = models.CharField(max_length=15)
    
    # Changed from college_name to college
    college = models.ForeignKey(College, on_delete=models.PROTECT, null=True, blank=True)
    
    degree = models.CharField(max_length=200)
    branch = models.CharField(max_length=200)
    current_year = models.PositiveIntegerField()
    current_semester = models.PositiveIntegerField()
    graduation_year = models.PositiveIntegerField()
    
    email_verified = models.BooleanField(default=False)
    email_verified_at = models.DateTimeField(null=True, blank=True)
    verification_token = models.CharField(max_length=255, null=True, blank=True)
    verification_token_expires = models.DateTimeField(null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "student_profiles"

    def __str__(self):
        return f"Student: {self.user.email}"


class AdminProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="admin_profile")
    
    ADMIN_LEVEL_CHOICES = [
        ("super_admin", "Super Admin"),
        ("admin", "Admin"),
    ]
    admin_level = models.CharField(max_length=20, choices=ADMIN_LEVEL_CHOICES, default="admin")
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "admin_profiles"

    def __str__(self):
        return f"Admin: {self.user.email}"