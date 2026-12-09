from ninja import Router
from ninja.errors import HttpError
from typing import List
from .models import InternshipProgram, CollegeInternshipSchedule
from .schemas import ProgramIn, ProgramOut, ScheduleIn, ScheduleOut
from apps.colleges.models import College

router = Router(tags=["Internships"])

@router.get("/", response=List[ProgramOut], auth=None)
def list_programs(request):
    """Public endpoint to list all published programs."""
    return InternshipProgram.objects.filter(is_published=True)

@router.post("/", response=ProgramOut)
def create_program(request, data: ProgramIn):
    """Admin only: Create a new internship program."""
    if request.auth.role != "admin":
        raise HttpError(403, "Only admins can perform this action")
        
    program = InternshipProgram(**data.dict())
    program.full_clean() # Validates total fee math
    program.save()
    return program

@router.post("/colleges/{college_id}/schedules/", response=ScheduleOut)
def create_schedule(request, college_id: int, data: ScheduleIn):
    """Admin only: Assign a schedule to a college."""
    if request.auth.role != "admin":
        raise HttpError(403, "Only admins can perform this action")
        
    college = College.objects.filter(id=college_id).first()
    if not college:
        raise HttpError(404, "College not found")
        
    program = InternshipProgram.objects.filter(id=data.internship_program_id).first()
    if not program:
        raise HttpError(404, "Program not found")

    schedule = CollegeInternshipSchedule(
        college=college,
        internship_program=program,
        start_date=data.start_date,
        end_date=data.end_date,
        max_students=data.max_students
    )
    schedule.full_clean()
    schedule.save()
    return schedule