from ninja import Schema
from typing import Optional, List

class VerificationOut(Schema):
    document_id: str
    document_type: str
    student_name: str
    internship_domain: str
    issue_date: str
    issuing_organizations: List[str]
    is_valid: bool
    revoked: bool = False
    revoked_reason: Optional[str] = None