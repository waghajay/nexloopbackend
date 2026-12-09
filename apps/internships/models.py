from django.db import models
from django.core.exceptions import ValidationError
from apps.colleges.models import College

class InternshipProgram(models.Model):
    title = models.CharField(max_length=255)
    slug = models.SlugField(unique=True)
    description = models.TextField()
    domain = models.CharField(max_length=100)  # Frontend, Backend, Data Science, etc.
    
    first_installment = models.DecimalField(max_digits=10, decimal_places=2)
    second_installment = models.DecimalField(max_digits=10, decimal_places=2)
    total_fee = models.DecimalField(max_digits=10, decimal_places=2)
    
    duration_weeks = models.PositiveIntegerField()
    is_published = models.BooleanField(default=False)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "internship_programs"
        ordering = ["title"]
        indexes = [models.Index(fields=["domain", "is_published"])]

    def __str__(self):
        return f"{self.title} ({self.domain})"

    def clean(self):
        if self.total_fee != (self.first_installment + self.second_installment):
            raise ValidationError("Total fee must equal first + second installment.")


class CollegeInternshipSchedule(models.Model):
    college = models.ForeignKey(College, on_delete=models.CASCADE, related_name="internship_schedules")
    internship_program = models.ForeignKey(InternshipProgram, on_delete=models.CASCADE)
    
    start_date = models.DateField()
    end_date = models.DateField()
    max_students = models.PositiveIntegerField(null=True, blank=True)
    enrolled_count = models.PositiveIntegerField(default=0)
    
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "college_internship_schedules"
        unique_together = ["college", "internship_program"]

    def __str__(self):
        return f"{self.college.code} - {self.internship_program.title}"

    def clean(self):
        if self.start_date and self.end_date and self.start_date >= self.end_date:
            raise ValidationError("End date must be after start date.")