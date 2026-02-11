"""
Main FastAPI application for HIPAA-compliant EMR system.
"""
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import timedelta

from app.database import get_db
from app.auth import (
    authenticate_user,
    create_access_token,
    get_current_user,
    require_role,
    ACCESS_TOKEN_EXPIRE_MINUTES
)
from app.schemas import Token, UserResponse
from app.models import User

# Create FastAPI application
app = FastAPI(
    title="EMR Backend API",
    description="HIPAA-compliant Electronic Medical Records System",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)


@app.get("/")
async def root():
    """Root endpoint - API health check"""
    return {
        "message": "EMR Backend API",
        "status": "running",
        "version": "1.0.0"
    }


@app.post("/login", response_model=Token)
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: AsyncSession = Depends(get_db)
):
    """
    OAuth2 compatible token login endpoint.
    
    Authenticates user with email and password, returns JWT access token.
    
    Args:
        form_data: OAuth2 form with username (email) and password
        db: Database session
        
    Returns:
        Token object with access_token and token_type
        
    Raises:
        HTTPException: If authentication fails
    """
    # Authenticate user (username field contains email)
    user = await authenticate_user(db, form_data.username, form_data.password)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Create access token
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.email, "role": user.role.value},
        expires_delta=access_token_expires
    )
    
    return {
        "access_token": access_token,
        "token_type": "bearer"
    }


@app.get("/users/me", response_model=UserResponse)
async def read_users_me(current_user: User = Depends(get_current_user)):
    """
    Get current authenticated user information.
    
    Args:
        current_user: Current authenticated user from JWT token
        
    Returns:
        Current user information
    """
    return current_user


@app.get("/health")
async def health_check():
    """Health check endpoint for monitoring"""
    return {
        "status": "healthy",
        "service": "emr-backend"
    }


# ============================================================================
# ROLE-BASED ACCESS CONTROL ENDPOINTS
# ============================================================================

@app.get("/admin-only")
async def admin_only_endpoint(current_user: User = Depends(require_role(["admin"]))):
    """
    Admin-only endpoint demonstrating strict RBAC.
    Only users with 'admin' role can access this endpoint.
    
    Args:
        current_user: Current authenticated user (must be admin)
        
    Returns:
        Success message with user information
    """
    return {
        "message": "Welcome to the admin-only area",
        "user": {
            "email": current_user.email,
            "role": current_user.role.value,
            "id": current_user.id
        },
        "access_level": "admin"
    }


@app.get("/medical-staff-only")
async def medical_staff_endpoint(
    current_user: User = Depends(require_role(["admin", "doctor", "nurse"]))
):
    """
    Endpoint accessible by all medical staff (admin, doctor, nurse).
    
    Args:
        current_user: Current authenticated user (must be medical staff)
        
    Returns:
        Success message with user information
    """
    return {
        "message": "Welcome to the medical staff area",
        "user": {
            "email": current_user.email,
            "role": current_user.role.value,
            "id": current_user.id
        },
        "access_level": "medical_staff"
    }


@app.get("/doctors-only")
async def doctors_only_endpoint(
    current_user: User = Depends(require_role(["doctor", "admin"]))
):
    """
    Endpoint accessible only by doctors and admins.
    Demonstrates multi-role access control.
    
    Args:
        current_user: Current authenticated user (must be doctor or admin)
        
    Returns:
        Success message with user information
    """
    return {
        "message": "Welcome to the doctors area",
        "user": {
            "email": current_user.email,
            "role": current_user.role.value,
            "id": current_user.id
        },
        "access_level": "doctor_or_admin",
        "note": "This endpoint demonstrates multi-role access"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
