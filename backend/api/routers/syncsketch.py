"""
SyncSketch API Router

This module provides FastAPI endpoints for interacting with SyncSketch reviews.
Handles connecting to reviews, adding/removing versions, and reordering items.
"""

from fastapi import APIRouter, HTTPException, status
from typing import Dict, Any

from backend.services.syncsketch_service import (
    connect_to_review,
    add_version_to_review,
    remove_version_from_review,
    reorder_review_items
)
from backend.models.schemas import (
    SyncSketchConnectRequest,
    SyncSketchConnectResponse,
    AddVersionRequest,
    AddVersionResponse,
    ReorderItemsRequest,
    ReorderItemsResponse
)


router = APIRouter(
    prefix="/syncsketch",
    tags=["syncsketch"]
)


@router.post(
    "/connect",
    response_model=SyncSketchConnectResponse,
    status_code=status.HTTP_200_OK,
    summary="Connect to SyncSketch review",
    description="Connect to a SyncSketch review by URL and retrieve review details"
)
async def connect_review(request: SyncSketchConnectRequest) -> SyncSketchConnectResponse:
    """
    Connect to a SyncSketch review using the provided URL.

    Args:
        request: SyncSketchConnectRequest containing the review URL

    Returns:
        SyncSketchConnectResponse with review details and items

    Raises:
        HTTPException: If connection fails or review URL is invalid
    """
    try:
        result = await connect_to_review(request.url)
        return SyncSketchConnectResponse(**result)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid review URL: {str(e)}"
        )
    except PermissionError as e:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Access denied: {str(e)}"
        )
    except ConnectionError as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Failed to connect to SyncSketch: {str(e)}"
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Unexpected error: {str(e)}"
        )


@router.post(
    "/add-version",
    response_model=AddVersionResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Add version to review",
    description="Add a new version/item to an existing SyncSketch review"
)
async def add_version(request: AddVersionRequest) -> AddVersionResponse:
    """
    Add a new version to a SyncSketch review.

    Args:
        request: AddVersionRequest containing review ID, file path, and metadata

    Returns:
        AddVersionResponse with the created item details

    Raises:
        HTTPException: If adding version fails or parameters are invalid
    """
    try:
        result = await add_version_to_review(
            review_id=request.review_id,
            file_path=request.file_path,
            name=request.name,
            description=request.description
        )
        return AddVersionResponse(**result)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid request parameters: {str(e)}"
        )
    except FileNotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"File not found: {str(e)}"
        )
    except PermissionError as e:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Access denied: {str(e)}"
        )
    except ConnectionError as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Failed to connect to SyncSketch: {str(e)}"
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Unexpected error: {str(e)}"
        )


@router.delete(
    "/remove-version/{item_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Remove version from review",
    description="Remove an item/version from a SyncSketch review"
)
async def remove_version(item_id: int) -> None:
    """
    Remove a version from a SyncSketch review.

    Args:
        item_id: The ID of the item to remove

    Returns:
        None (204 No Content on success)

    Raises:
        HTTPException: If removal fails or item not found
    """
    try:
        await remove_version_from_review(item_id)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid item ID: {str(e)}"
        )
    except FileNotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Item not found: {str(e)}"
        )
    except PermissionError as e:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Access denied: {str(e)}"
        )
    except ConnectionError as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Failed to connect to SyncSketch: {str(e)}"
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Unexpected error: {str(e)}"
        )


@router.put(
    "/reorder",
    response_model=ReorderItemsResponse,
    status_code=status.HTTP_200_OK,
    summary="Reorder items in review",
    description="Reorder items/versions within a SyncSketch review"
)
async def reorder_items(request: ReorderItemsRequest) -> ReorderItemsResponse:
    """
    Reorder items in a SyncSketch review.

    Args:
        request: ReorderItemsRequest containing review ID and new item order

    Returns:
        ReorderItemsResponse with updated item positions

    Raises:
        HTTPException: If reordering fails or parameters are invalid
    """
    try:
        result = await reorder_review_items(
            review_id=request.review_id,
            item_order=request.item_order
        )
        return ReorderItemsResponse(**result)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid request parameters: {str(e)}"
        )
    except FileNotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Review or items not found: {str(e)}"
        )
    except PermissionError as e:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Access denied: {str(e)}"
        )
    except ConnectionError as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Failed to connect to SyncSketch: {str(e)}"
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Unexpected error: {str(e)}"
        )
