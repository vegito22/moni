"""Asset category, subcategory, and value endpoints."""

from fastapi import APIRouter, Depends

from app.dependencies import get_asset_service
from app.services.asset import AssetService

from .schemas import (
    AssetCategoryResponse,
    AssetSubCategoryResponse,
    AssetValueHistoryResponse,
    AssetValueUpdateRequest,
    CreateAssetCategoryRequest,
)

router = APIRouter(prefix="/asset_categories", tags=["assets"])


@router.get("", response_model=list[AssetCategoryResponse])
def get_asset_categories(
    asset_service: AssetService = Depends(get_asset_service),
):
    """Get all asset categories with their subcategories."""
    result = []
    categories = asset_service.list_asset_categories()
    for category in categories:
        subcategories = asset_service.list_asset_subcategories(category.id)
        result.append(
            AssetCategoryResponse(
                id=category.id,
                name=category.name,
                description=category.description,
                subcategories=[
                    AssetSubCategoryResponse(
                        id=subcategory.id,
                        name=subcategory.name,
                        description=subcategory.description,
                    )
                    for subcategory in subcategories
                ],
            )
        )
    return result


@router.post("")
def create_asset_category(
    request: CreateAssetCategoryRequest,
    asset_service: AssetService = Depends(get_asset_service),
):
    """Create a new asset category."""
    return asset_service.add_asset_category(request.name, request.description)


@router.delete("/{category_id}")
def delete_asset_category(
    category_id: int,
    asset_service: AssetService = Depends(get_asset_service),
):
    """Delete an asset category."""
    return asset_service.delete_asset_category(category_id)


# Category values
@router.get("/{category_id}/value")
def get_category_value(
    category_id: int,
    asset_service: AssetService = Depends(get_asset_service),
):
    """Get the value of an asset category."""
    return asset_service.get_asset_value(
        asset_category_id=category_id, asset_sub_category_id=None
    )


@router.post("/{category_id}/value")
def set_category_value(
    category_id: int,
    request: AssetValueUpdateRequest,
    asset_service: AssetService = Depends(get_asset_service),
):
    """Set the value of an asset category."""
    return asset_service.add_asset_value(
        asset_category_id=category_id, asset_sub_category_id=None, value=request.value
    )


# Subcategories
@router.post("/{category_id}/subcategories/")
def create_subcategory(
    category_id: int,
    request: CreateAssetCategoryRequest,
    asset_service: AssetService = Depends(get_asset_service),
):
    """Create a subcategory under an asset category."""
    return asset_service.add_asset_sub_category(
        category_id=category_id, name=request.name, description=request.description
    )


@router.delete("/subcategories/{subcategory_id}")
def delete_subcategory(
    subcategory_id: int,
    asset_service: AssetService = Depends(get_asset_service),
):
    """Delete a subcategory."""
    return asset_service.delete_asset_subcategory(subcategory_id)


# Subcategory values
@router.get("/{category_id}/subcategories/{subcategory_id}/value")
def get_subcategory_value(
    category_id: int,
    subcategory_id: int,
    asset_service: AssetService = Depends(get_asset_service),
):
    """Get the value of a subcategory."""
    return asset_service.get_asset_value(
        asset_category_id=category_id, asset_sub_category_id=subcategory_id
    )


@router.post("/{category_id}/subcategories/{subcategory_id}/value")
def set_subcategory_value(
    category_id: int,
    subcategory_id: int,
    request: AssetValueUpdateRequest,
    asset_service: AssetService = Depends(get_asset_service),
):
    """Set the value of a subcategory."""
    return asset_service.add_asset_value(
        asset_category_id=category_id,
        asset_sub_category_id=subcategory_id,
        value=request.value,
    )


# Asset summaries router
summaries_router = APIRouter(prefix="/asset_summaries", tags=["assets"])


@summaries_router.get("")
def get_asset_summaries(
    asset_service: AssetService = Depends(get_asset_service),
):
    """Get asset summaries including total categories, total value, and distribution."""
    categories = asset_service.list_asset_categories()

    total_categories = len(categories)
    total_asset_value = 0.0
    category_distribution = []

    for category in categories:
        category_value = 0.0

        # Get subcategories and their values
        subcategories = asset_service.list_asset_subcategories(category.id)

        if subcategories:
            # Sum up subcategory values
            for subcategory in subcategories:
                try:
                    value_result = asset_service.get_asset_value(
                        asset_category_id=category.id,
                        asset_sub_category_id=subcategory.id,
                    )
                    if value_result and value_result.value:
                        category_value += value_result.value
                        total_asset_value += value_result.value
                except Exception:
                    continue
        else:
            # Get value for the category itself
            try:
                value_result = asset_service.get_asset_value(
                    asset_category_id=category.id, asset_sub_category_id=None
                )
                if value_result and value_result.value:
                    category_value = value_result.value
                    total_asset_value += category_value
            except Exception:
                pass

        # Only add categories with values to the distribution
        if category_value > 0:
            category_distribution.append(
                {
                    "category_id": category.id,
                    "category_name": category.name,
                    "value": category_value,
                    "percentage": 0.0,
                }
            )

    # Calculate percentages
    if total_asset_value > 0 and category_distribution:
        for cat in category_distribution:
            cat["percentage"] = round((cat["value"] / total_asset_value) * 100, 2)

    return {
        "total_categories": total_categories,
        "total_asset_value": total_asset_value,
        "category_distribution": category_distribution,
    }


# Asset value history router
history_router = APIRouter(prefix="/asset_value_history", tags=["assets"])


@history_router.get("", response_model=list[AssetValueHistoryResponse])
def get_asset_value_history(
    asset_service: AssetService = Depends(get_asset_service),
):
    """Get all asset value history snapshots."""
    records = asset_service.get_asset_value_history()
    return [
        AssetValueHistoryResponse(
            id=r.id,
            total_value=r.total_value,
            captured_at=r.captured_at,
        )
        for r in records
    ]
