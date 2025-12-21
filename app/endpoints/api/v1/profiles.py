"""Profile CRUD endpoints."""

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import JSONResponse

from app.dependencies import get_profile_service
from app.services.profile import ProfileService

from .schemas import (
    CreateProfileRequest,
    ProfileResponse,
    UpdateProfileRequest,
)

router = APIRouter(prefix="/profiles", tags=["profiles"])


@router.get("/me", response_model=ProfileResponse)
async def get_current_profile(
    profile_service: ProfileService = Depends(get_profile_service),
):
    """Get the current user's profile."""
    profile = profile_service.get_profile("default")
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")
    return profile


@router.get("/{user_id}", response_model=ProfileResponse)
async def get_profile(
    user_id: str,
    profile_service: ProfileService = Depends(get_profile_service),
):
    """Get a profile by user_id."""
    profile = profile_service.get_profile(user_id)
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")
    return profile


@router.post("", response_model=ProfileResponse)
async def create_profile(
    request: CreateProfileRequest,
    profile_service: ProfileService = Depends(get_profile_service),
):
    """Create a new profile."""
    # Convert Pydantic model to dict for JSON storage
    preferences_dict = request.preferences.model_dump() if request.preferences else None
    profile = profile_service.create_profile(
        display_name=request.display_name,
        email=request.email,
        currency=request.currency,
        date_format=request.date_format,
        preferences=preferences_dict,
    )
    return profile


@router.put("/{user_id}", response_model=ProfileResponse)
async def update_profile(
    user_id: str,
    request: UpdateProfileRequest,
    profile_service: ProfileService = Depends(get_profile_service),
):
    """Update an existing profile."""
    # Convert Pydantic model to dict for JSON storage
    preferences_dict = request.preferences.model_dump() if request.preferences else None
    profile = profile_service.update_profile(
        user_id=user_id,
        display_name=request.display_name,
        email=request.email,
        currency=request.currency,
        date_format=request.date_format,
        preferences=preferences_dict,
    )
    if not profile:
        return JSONResponse(status_code=404, content={"error": "Profile not found"})
    return profile


@router.delete("/{user_id}")
async def delete_profile(
    user_id: str,
    profile_service: ProfileService = Depends(get_profile_service),
):
    """Delete a profile."""
    success = profile_service.delete_profile(user_id)
    if not success:
        return JSONResponse(status_code=404, content={"error": "Profile not found"})
    return {"message": "Profile deleted successfully"}
