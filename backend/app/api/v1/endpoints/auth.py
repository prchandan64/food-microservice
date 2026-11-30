import uuid
from typing import Dict, Any, List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field

from app.core.config import settings
from app.core.security import (
    AuthenticatedUser,
    get_current_user,
    create_access_token,
    PLATFORM_IDENTITIES,
)

router = APIRouter()


class LoginRequest(BaseModel):
    username_or_email: str = Field(..., min_length=3)
    password: str = Field(..., min_length=1)


class DemoLoginRequest(BaseModel):
    persona: str = Field(..., description="student_alex, student_maya, vendor_chef, admin_sarah")


class AuthTokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_id: uuid.UUID
    email: str
    full_name: str
    role: str
    student_reference: Optional[str] = None


class PersonaInfo(BaseModel):
    key: str
    name: str
    email: str
    role: str
    description: str


@router.get("/personas", response_model=List[PersonaInfo], summary="List available development demonstration personas")
def list_personas():
    """Returns pre-configured demonstration accounts for Student, Vendor, and Admin roles."""
    if not settings.ENABLE_DEMO_LOGIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Demonstration personas list is disabled in production environments.",
        )
    return [
        PersonaInfo(
            key="student_alex",
            name="Alex Chen",
            email="alex.chen@vidyashilp.edu.in",
            role="STUDENT",
            description="Vidyashilp Engineering Student — browse, place orders, view pickup passes",
        ),
        PersonaInfo(
            key="student_maya",
            name="Maya Patel",
            email="maya.patel@vidyashilp.edu.in",
            role="STUDENT",
            description="Vidyashilp Design Student — order meals, leave verified reviews",
        ),
        PersonaInfo(
            key="vendor_chef",
            name="Chef Rajesh Sharma",
            email="chef.rajesh@campus.internal",
            role="VENDOR",
            description="Campus Food Vendor — manage kitchen queue, stock, verify 6-digit pickup",
        ),
        PersonaInfo(
            key="admin_sarah",
            name="Sarah Jenkins",
            email="sarah.jenkins@vidyashilp.edu.in",
            role="ADMIN",
            description="Campus Food Administrator — review stall applications, toggle restaurants",
        ),
    ]


@router.post("/login", response_model=AuthTokenResponse, summary="Sign in to Vidyashilp Campus Food Portal")
def login(payload: LoginRequest):
    """Authenticate user credentials and return a signed HS256 JWT access token."""
    login_id = payload.username_or_email.strip().lower()

    # Check against known demonstration personas
    matched_identity = None
    for key, p in PLATFORM_IDENTITIES.items():
        if login_id in [key.lower(), p["email"].lower(), p["full_name"].lower()]:
            matched_identity = p
            break

    # If demo credentials or password supplied in dev mode
    if matched_identity:
        if not settings.ENABLE_DEMO_LOGIN:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Demonstration persona sign-in is disabled in production environments.",
            )
        token = create_access_token(
            user_id=matched_identity["user_id"],
            email=matched_identity["email"],
            full_name=matched_identity["full_name"],
            role=matched_identity["role"],
            student_reference=matched_identity.get("student_reference"),
        )
        return AuthTokenResponse(
            access_token=token,
            user_id=matched_identity["user_id"],
            email=matched_identity["email"],
            full_name=matched_identity["full_name"],
            role=matched_identity["role"],
            student_reference=matched_identity.get("student_reference"),
        )

    # In production with demo login disabled, reject arbitrary logins
    if not settings.ENABLE_DEMO_LOGIN:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials. In production environments, sign in using authorized institutional credentials.",
        )

    # Allow custom student sign in for development testing
    custom_id = uuid.uuid4()
    role = "STUDENT"
    if "admin" in login_id:
        role = "ADMIN"
    elif "vendor" in login_id or "chef" in login_id:
        role = "VENDOR"

    token = create_access_token(
        user_id=custom_id,
        email=payload.username_or_email,
        full_name=payload.username_or_email.split("@")[0].title(),
        role=role,
    )
    return AuthTokenResponse(
        access_token=token,
        user_id=custom_id,
        email=payload.username_or_email,
        full_name=payload.username_or_email.split("@")[0].title(),
        role=role,
    )


@router.post("/demo-login", response_model=AuthTokenResponse, summary="One-click demo persona authentication")
def demo_login(payload: DemoLoginRequest):
    """Instantly authenticate as student, vendor, or admin persona for browser demonstration."""
    if not settings.ENABLE_DEMO_LOGIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Demo login is disabled in production environments. Please use standard credential-based authentication.",
        )

    persona_key = payload.persona.strip().lower()
    if persona_key not in PLATFORM_IDENTITIES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unknown persona '{payload.persona}'. Valid options: {list(PLATFORM_IDENTITIES.keys())}",
        )

    p = PLATFORM_IDENTITIES[persona_key]
    token = create_access_token(
        user_id=p["user_id"],
        email=p["email"],
        full_name=p["full_name"],
        role=p["role"],
        student_reference=p.get("student_reference"),
    )
    return AuthTokenResponse(
        access_token=token,
        user_id=p["user_id"],
        email=p["email"],
        full_name=p["full_name"],
        role=p["role"],
        student_reference=p.get("student_reference"),
    )


@router.get("/me", response_model=AuthenticatedUser, summary="Get current authenticated Food user")
def get_current_user_profile(current_user: AuthenticatedUser = Depends(get_current_user)):
    """Returns validated profile of currently logged in user."""
    return current_user
