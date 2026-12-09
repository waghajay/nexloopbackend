from ninja import Schema
from typing import Optional

class CollegeIn(Schema):
    name: str
    code: str
    city: str
    state: str
    is_active: Optional[bool] = True

class CollegeOut(Schema):
    id: int
    name: str
    code: str
    city: str
    state: str
    is_active: bool