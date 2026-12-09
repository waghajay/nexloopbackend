import pytest
from django.urls import reverse
from apps.documents.models import Document, DocumentSequence
from apps.payments.models import Payment
from rest_framework_simplejwt.tokens import RefreshToken

@pytest.fixture
def admin_user(db):
    from apps.accounts.models import User, AdminProfile
    user = User.objects.create_user(
        email="admin@nexloop.com",
        password="AdminPass123!",
        first_name="Super",
        last_name="Admin",
        role="admin"
    )
    AdminProfile.objects.create(user=user, admin_level="super_admin")
    return user

@pytest.fixture
def student_with_enrollment(db, user):
    from apps.accounts.models import StudentProfile
    from apps.colleges.models import College
    from apps.internships.models import InternshipProgram, CollegeInternshipSchedule
    from apps.applications.models import InternshipApplication
    from datetime import date
    
    user.role = "student"
    user.save()
    
    college = College.objects.create(name="Test Col", code="TC", city="C", state="S")
    program = InternshipProgram.objects.create(
        title="Prog", slug="prog", description="Desc", domain="Dev",
        first_installment=999, second_installment=1000, total_fee=1999, duration_weeks=8
    )
    schedule = CollegeInternshipSchedule.objects.create(
        college=college, internship_program=program, start_date=date.today(), end_date=date.today()
    )
    profile = StudentProfile.objects.create(
        user=user, mobile_number="1234567890", college=college, degree="B.Tech",
        branch="CS", current_year=3, current_semester=6, graduation_year=2026, email_verified=True
    )
    application = InternshipApplication.objects.create(
        student=profile, internship_program=program, college=college, college_schedule=schedule,
        first_installment_amount=999, second_installment_amount=1000, total_fee_amount=1999,
        status="enrolled"
    )
    return user, application


def test_student_dashboard(client, student_with_enrollment):
    user, _ = student_with_enrollment
    token = str(RefreshToken.for_user(user).access_token)
    resp = client.get("/api/v1/dashboard/student/", HTTP_AUTHORIZATION=f"Bearer {token}")
    assert resp.status_code == 200
    data = resp.json()
    assert data["application"]["status"] == "enrolled"
    assert data["profile"]["email"] == user.email


def test_admin_stats(client, admin_user):
    token = str(RefreshToken.for_user(admin_user).access_token)
    resp = client.get("/api/v1/dashboard/admin/stats/", HTTP_AUTHORIZATION=f"Bearer {token}")
    assert resp.status_code == 200
    data = resp.json()
    assert "total_students" in data
    assert "total_revenue" in data


def test_document_verification_public(client, student_with_enrollment):
    _, application = student_with_enrollment
    from apps.documents.services import generate_document_for_application
    doc = generate_document_for_application(application, "offer_letter")
    
    resp = client.get(f"/api/v1/documents/verify/{doc.document_id}/")
    assert resp.status_code == 200
    data = resp.json()
    assert data["document_id"] == doc.document_id
    assert data["is_valid"] is True


def test_document_id_sequence(db):  # <-- Add db here
    from apps.documents.services import generate_document_id
    id1 = generate_document_id("offer_letter")
    id2 = generate_document_id("offer_letter")
    id3 = generate_document_id("certificate")
    
    assert id1 != id2
    assert "OL" in id1
    assert "CC" in id3
    assert id1.endswith("00001")
    assert id2.endswith("00002")