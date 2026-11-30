import uuid
import hmac
import hashlib
import secrets
from datetime import datetime, timezone, timedelta
from typing import Optional, Dict, Any, List
from pydantic import BaseModel
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import JWTError, jwt
from app.core.config import settings

security_scheme = HTTPBearer(auto_error=False)


class AuthenticatedUser(BaseModel):
    user_id: uuid.UUID
    email: str
    full_name: str
    role: str  # STUDENT, ADMIN, DRIVER, VENDOR
    student_reference: Optional[str] = None
    is_mock: bool = False


# Platform pre-defined test identities for seamless development / academic evaluation
PLATFORM_IDENTITIES: Dict[str, Dict[str, Any]] = {
    "student_alex": {
        "user_id": uuid.UUID("11111111-1111-4111-a111-111111111111"),
        "email": "alex.chen@university.edu",
        "full_name": "Alex Chen",
        "role": "STUDENT",
        "student_reference": "STD-2026-001",
    },
    "student_maya": {
        "user_id": uuid.UUID("22222222-2222-4222-a222-222222222222"),
        "email": "maya.patel@university.edu",
        "full_name": "Maya Patel",
        "role": "STUDENT",
        "student_reference": "STD-2026-002",
    },
    "student_liam": {
        "user_id": uuid.UUID("33333333-3333-4333-a333-333333333333"),
        "email": "liam.oconnor@university.edu",
        "full_name": "Liam O'Connor",
        "role": "STUDENT",
        "student_reference": "STD-2026-003",
    },
    "admin_sarah": {
        "user_id": uuid.UUID("88888888-8888-4888-a888-888888888888"),
        "email": "sarah.jenkins@university.edu",
        "full_name": "Sarah Jenkins",
        "role": "ADMIN",
        "student_reference": None,
    },
    "vendor_chef": {
        "user_id": uuid.UUID("77777777-7777-4777-a777-777777777777"),
        "email": "chef.rajesh@campus.internal",
        "full_name": "Chef Rajesh Sharma",
        "role": "VENDOR",
        "student_reference": None,
    },
}


def create_access_token(
    user_id: uuid.UUID,
    email: str,
    full_name: str,
    role: str,
    student_reference: Optional[str] = None,
    expires_delta: Optional[timedelta] = None,
    audience: str = "food-service",
) -> str:
    """Issues a cryptographically signed HS256 JWT access token."""
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)

    to_encode = {
        "sub": str(user_id),
        "email": email,
        "full_name": full_name,
        "role": role,
        "student_reference": student_reference,
        "aud": audience,
        "exp": expire,
        "iat": datetime.now(timezone.utc),
    }
    return jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


def generate_pickup_code() -> str:
    """Generate a secure, memorable 6-digit numeric pickup verification code."""
    return f"{secrets.randbelow(900000) + 100000}"


def hash_pickup_code(pickup_code: str, order_id: str) -> str:
    """Computes HMAC-SHA256 signature of pickup code keyed with SECRET_KEY and salt."""
    key = settings.SECRET_KEY.encode("utf-8")
    msg = f"{order_id}:{pickup_code.strip()}".encode("utf-8")
    return hmac.new(key, msg, hashlib.sha256).hexdigest()


def verify_pickup_code(pickup_code: str, order_id: str, stored_hash: str) -> bool:
    """Constant-time verification of pickup code against stored hash."""
    expected = hash_pickup_code(pickup_code, order_id)
    return hmac.compare_digest(expected, stored_hash)


def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security_scheme),
) -> AuthenticatedUser:
    """Extract and securely verify authenticated user token from Authorization Bearer header.
    Validates signature, expiration, and shared campus platform audience.
    In development mode without token, falls back gracefully to default student Alex Chen.
    """
    if credentials and credentials.credentials:
        token = credentials.credentials

        # Handle development mock token prefixes
        if token.startswith("dev_"):
            if not settings.ENABLE_DEMO_LOGIN or settings.ENVIRONMENT.lower() == "production":
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Development mock tokens are disabled in production mode. Please provide a valid signed JWT.",
                    headers={"WWW-Authenticate": "Bearer"},
                )
            key = token.replace("dev_", "")
            if key in PLATFORM_IDENTITIES:
                d = PLATFORM_IDENTITIES[key]
                return AuthenticatedUser(
                    user_id=d["user_id"],
                    email=d["email"],
                    full_name=d["full_name"],
                    role=d["role"],
                    student_reference=d.get("student_reference"),
                    is_mock=True,
                )

        # Standard JWT validation: verifies HMAC signature, expiry, and audience
        try:
            # We verify token against configured SECRET_KEY
            unverified_claims = jwt.get_unverified_claims(token)
            aud = unverified_claims.get("aud")

            # Check audience against allowed audiences
            if aud not in settings.ALLOWED_JWT_AUDIENCES and not (isinstance(aud, list) and any(a in settings.ALLOWED_JWT_AUDIENCES for a in aud)):
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail=f"Invalid token audience: {aud}",
                    headers={"WWW-Authenticate": "Bearer"},
                )

            payload = jwt.decode(
                token,
                settings.SECRET_KEY,
                algorithms=[settings.ALGORITHM],
                audience=aud,
            )

            user_id_str = payload.get("sub")
            if not user_id_str:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Token missing subject identifier",
                    headers={"WWW-Authenticate": "Bearer"},
                )

            return AuthenticatedUser(
                user_id=uuid.UUID(user_id_str),
                email=payload.get("email", ""),
                full_name=payload.get("full_name", "Platform User"),
                role=payload.get("role", "STUDENT"),
                student_reference=payload.get("student_reference"),
                is_mock=False,
            )
        except JWTError as e:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail=f"Invalid or expired JWT token: {str(e)}",
                headers={"WWW-Authenticate": "Bearer"},
            )

    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Authentication required. Please sign in to access Food portal features.",
        headers={"WWW-Authenticate": "Bearer"},
    )


def require_role(allowed_roles: List[str]):
    """Enforces role-based access control (RBAC). Admin always has broad access."""
    def role_checker(current_user: AuthenticatedUser = Depends(get_current_user)) -> AuthenticatedUser:
        if current_user.role == "ADMIN":
            return current_user
        if current_user.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Access denied: Requires one of {allowed_roles} role, current role is {current_user.role}",
            )
        return current_user
    return role_checker
