from ninja import Schema
from pydantic import EmailStr, Field

class RegistrationIn(Schema):
    email: EmailStr
    password: str = Field(min_length=8)
    first_name: str
    last_name: str
    mobile_number: str
    college_id: int             # Changed
    degree: str
    branch: str
    current_year: int
    current_semester: int
    graduation_year: int
    internship_program_id: int  # Now used

class LoginIn(Schema):
    email: EmailStr
    password: str

class TokenOut(Schema):
    access: str
    refresh: str

class UserOut(Schema):
    id: int
    email: str
    first_name: str
    last_name: str
    role: str

class VerificationIn(Schema):
    token: str