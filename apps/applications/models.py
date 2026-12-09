from django.db import models
from apps.accounts.models import StudentProfile
from apps.colleges.models import College
from apps.internships.models import InternshipProgram, CollegeInternshipSchedule

class InternshipApplication(models.Model):
    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE, related_name="applications")
    internship_program = models.ForeignKey(InternshipProgram, on_delete=models.PROTECT)
    college = models.ForeignKey(College, on_delete=models.PROTECT)
    college_schedule = models.ForeignKey(CollegeInternshipSchedule, on_delete=models.PROTECT, null=True, blank=True)
    
    # Historical pricing snapshot
    first_installment_amount = models.DecimalField(max_digits=10, decimal_places=2)
    second_installment_amount = models.DecimalField(max_digits=10, decimal_places=2)
    total_fee_amount = models.DecimalField(max_digits=10, decimal_places=2)
    
    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("email_verified", "Email Verified"),
        ("first_payment_pending", "First Payment Pending"),
        ("first_payment_verified", "First Payment Verified"),
        ("enrolled", "Enrolled"),
        ("second_payment_pending", "Second Payment Pending"),
        ("completed", "Completed"),
        ("rejected", "Rejected"),
        ("cancelled", "Cancelled"),
    ]
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default="pending")
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    notes = models.TextField(blank=True, default="")

    class Meta:
        db_table = "internship_applications"
        ordering = ["-created_at"]
        # One application per student per program
        unique_together = ["student", "internship_program"]

    def __str__(self):
        return f"{self.student.user.email} - {self.internship_program.title}"