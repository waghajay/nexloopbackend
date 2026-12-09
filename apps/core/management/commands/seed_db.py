from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone
from datetime import date, timedelta
import secrets

from apps.colleges.models import College
from apps.internships.models import InternshipProgram, CollegeInternshipSchedule
from apps.accounts.models import User, StudentProfile
from apps.applications.models import InternshipApplication

class Command(BaseCommand):
    help = "Seeds the database with initial College, Program, Schedule, and a test Student."

    def handle(self, *args, **options):
        with transaction.atomic():
            # 1. Create or Update College
            college, created = College.objects.get_or_create(
                code="2113",
                defaults={
                    "name": "Maharashtra Institute Of Technology",
                    "city": "Chhatrapati Sambhajinagar",
                    "state": "Maharashtra",
                    "is_active": True,
                }
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f"Created College: {college.name}"))
            else:
                self.stdout.write(self.style.WARNING(f"College already exists: {college.name}"))

            # 2. Create or Update Internship Program
            program, created = InternshipProgram.objects.get_or_create(
                slug="IPT2026",
                defaults={
                    "title": "Implant Training",
                    "description": "IMP",
                    "domain": "Backend Development",
                    "first_installment": 999,
                    "second_installment": 1000,
                    "total_fee": 1999,
                    "duration_weeks": 16,
                    "is_published": True,
                }
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f"Created Program: {program.title}"))
            else:
                self.stdout.write(self.style.WARNING(f"Program already exists: {program.title}"))

            # 3. Create or Update Schedule
            schedule, created = CollegeInternshipSchedule.objects.get_or_create(
                college=college,
                internship_program=program,
                defaults={
                    "start_date": date(2026, 12, 28),
                    "end_date": date(2027, 4, 27),
                    "max_students": 100,
                    "is_active": True,
                }
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f"Created Schedule for {college.code} - {program.title}"))
            else:
                self.stdout.write(self.style.WARNING(f"Schedule already exists for {college.code} - {program.title}"))

            # 4. Create or Update Test Student
            student_email = "awagh3120@gmail.com"
            user, created = User.objects.get_or_create(
                email=student_email,
                defaults={
                    "first_name": "Ajay",
                    "last_name": "Wagh",
                    "role": "student",
                    "is_active": True
                }
            )
            
            if created:
                user.set_password("Ajay@1234")
                user.save()
                
                token = secrets.token_urlsafe(32)
                expires_at = timezone.now() + timedelta(hours=24)
                
                profile = StudentProfile.objects.create(
                    user=user,
                    mobile_number="9356987231",
                    college=college,
                    degree="B.Tech",
                    branch="Computer science and design",
                    current_year=4,
                    current_semester=8,
                    graduation_year=2027,
                    verification_token=token,
                    verification_token_expires=expires_at
                )
                
                InternshipApplication.objects.create(
                    student=profile,
                    internship_program=program,
                    college=college,
                    college_schedule=schedule,
                    first_installment_amount=program.first_installment,
                    second_installment_amount=program.second_installment,
                    total_fee_amount=program.total_fee,
                    status="pending"
                )
                
                self.stdout.write(self.style.SUCCESS(f"Created Student: {student_email}"))
                self.stdout.write(self.style.WARNING(f"VERIFICATION TOKEN: {token}"))
            else:
                self.stdout.write(self.style.WARNING(f"Student already exists: {student_email}"))

            self.stdout.write(self.style.SUCCESS("\nDatabase seeding complete!"))
            
            
            
            
# python manage.py create_super_admin --email admin@nexloopedutech.in --password admin12345 --first_name "Super" --last_name "Admin"