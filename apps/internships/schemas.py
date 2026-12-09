from ninja import Schema
from typing import Optional
from datetime import date

class ProgramIn(Schema):
    title: str
    slug: str
    description: str
    domain: str
    first_installment: float
    second_installment: float
    total_fee: float
    duration_weeks: int
    is_published: Optional[bool] = False

class ProgramOut(Schema):
    id: int
    title: str
    slug: str
    domain: str
    total_fee: float
    duration_weeks: int
    is_published: bool

class ScheduleIn(Schema):
    internship_program_id: int
    start_date: date
    end_date: date
    max_students: Optional[int] = None

class ScheduleOut(Schema):
    id: int
    internship_program_id: int
    start_date: date
    end_date: date
    max_students: Optional[int]
    enrolled_count: int
    is_active: bool