from django.http import HttpRequest
from ninja import NinjaAPI

from apps.core.api import router as core_router
from apps.core.auth import JWTAuth
from apps.accounts.api import router as auth_router
from apps.colleges.api import router as colleges_router
from apps.internships.api import router as internships_router
from apps.payments.api import router as payments_router
from apps.documents.api import router as documents_router # Add this
from apps.notifications.api import router as notifications_router # Add this
from apps.dashboard.api import router as dashboard_router  # Add this

api = NinjaAPI(
    title="NEXLOOP EduTech API",
    version="0.8.0-phase8", # Bump version
    description="Internship management platform backend.",
    auth=JWTAuth(),
    docs_url="/docs",           # <-- No trailing slash
    openapi_url="/openapi.json", # <-- No trailing slash
)

api.add_router("/", core_router)
api.add_router("/auth", auth_router)
api.add_router("/colleges", colleges_router)
api.add_router("/internships", internships_router)
api.add_router("/payments", payments_router)
api.add_router("/documents", documents_router) # Add this
api.add_router("/notifications", notifications_router) # Add this
api.add_router("/dashboard", dashboard_router) # Add this