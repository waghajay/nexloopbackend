from django.db import models
from apps.applications.models import InternshipApplication
from apps.accounts.models import User

class Payment(models.Model):
    application = models.ForeignKey(InternshipApplication, on_delete=models.CASCADE, related_name="payments")
    
    INSTALLMENT_CHOICES = [
        ("first", "First Installment"),
        ("second", "Second Installment"),
    ]
    installment_type = models.CharField(max_length=20, choices=INSTALLMENT_CHOICES)
    
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    
    razorpay_order_id = models.CharField(max_length=100, unique=True)
    razorpay_payment_id = models.CharField(max_length=100, null=True, blank=True)
    razorpay_signature = models.CharField(max_length=255, null=True, blank=True)
    
    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("processing", "Processing"),
        ("completed", "Completed"),
        ("failed", "Failed"),
        ("refunded", "Refunded"),
    ]
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending")
    
    webhook_received = models.BooleanField(default=False)
    webhook_processed_at = models.DateTimeField(null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    failure_reason = models.TextField(blank=True, default="")

    class Meta:
        db_table = "payments"
        ordering = ["-created_at"]
        # One payment per installment per application
        unique_together = ["application", "installment_type"]

    def __str__(self):
        return f"{self.application.student.user.email} - {self.installment_type} - {self.status}"


class SecondInstallmentCampaign(models.Model):
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True, default="")
    
    is_published = models.BooleanField(default=False)
    published_at = models.DateTimeField(null=True, blank=True)
    published_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name="published_campaigns")
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "second_installment_campaigns"
        ordering = ["-created_at"]