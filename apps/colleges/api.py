from ninja import Router
from ninja.errors import HttpError
from typing import List
from .models import College
from .schemas import CollegeIn, CollegeOut

router = Router(tags=["Colleges"])

@router.get("/", response=List[CollegeOut], auth=None)
def list_colleges(request):
    """Public endpoint to list all active colleges."""
    return College.objects.filter(is_active=True)

@router.post("/", response=CollegeOut)
def create_college(request, data: CollegeIn):
    """Admin only: Create a new college."""
    if request.auth.role != "admin":
        raise HttpError(403, "Only admins can perform this action")
    if College.objects.filter(code=data.code).exists():
        raise HttpError(409, "College with this code already exists")
    
    college = College.objects.create(**data.dict())
    return college