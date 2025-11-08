"""
Flow API Router

This module provides FastAPI endpoints for Flow integration operations.
Handles project listing and version search functionality with comprehensive
error handling and validation.
"""

from typing import List
from fastapi import APIRouter, HTTPException, status
from fastapi.responses import JSONResponse

from backend.services.flow_service import (
    get_flow_projects,
    search_flow_versions
)
from backend.models.schemas import (
    FlowProject,
    FlowSearchRequest,
    FlowSearchResponse
)


# Initialize router with prefix and tags
router = APIRouter(
    prefix="/flow",
    tags=["flow"],
    responses={
        500: {"description": "Internal server error"},
        503: {"description": "Flow service unavailable"}
    }
)


@router.get(
    "/projects",
    response_model=List[FlowProject],
    status_code=status.HTTP_200_OK,
    summary="List all Flow projects",
    description="Retrieves a list of all available projects from Flow service."
)
async def list_projects():
    """
    List all Flow projects.

    Returns:
        List[FlowProject]: List of all projects with their metadata

    Raises:
        HTTPException: 503 if Flow service is unavailable
        HTTPException: 500 for other internal errors
    """
    try:
        projects = await get_flow_projects()
        return projects
    except ConnectionError as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Flow service is unavailable: {str(e)}"
        )
    except TimeoutError as e:
        raise HTTPException(
            status_code=status.HTTP_504_GATEWAY_TIMEOUT,
            detail=f"Flow service timeout: {str(e)}"
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Invalid data received from Flow service: {str(e)}"
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve projects: {str(e)}"
        )


@router.post(
    "/search",
    response_model=FlowSearchResponse,
    status_code=status.HTTP_200_OK,
    summary="Search Flow versions",
    description="Search for Flow versions with optional filters for project, environment, and date range."
)
async def search_versions(request: FlowSearchRequest):
    """
    Search Flow versions with filters.

    Args:
        request (FlowSearchRequest): Search parameters including:
            - project_id: Optional project filter
            - environment: Optional environment filter (dev, staging, prod)
            - start_date: Optional start date filter
            - end_date: Optional end date filter
            - limit: Maximum number of results (default: 100)
            - offset: Pagination offset (default: 0)

    Returns:
        FlowSearchResponse: Search results with matching versions and metadata

    Raises:
        HTTPException: 400 for invalid request parameters
        HTTPException: 503 if Flow service is unavailable
        HTTPException: 500 for other internal errors
    """
    try:
        # Validate date range if both dates are provided
        if request.start_date and request.end_date:
            if request.start_date > request.end_date:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="start_date must be before end_date"
                )

        # Validate pagination parameters
        if request.limit is not None and request.limit < 1:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="limit must be greater than 0"
            )

        if request.offset is not None and request.offset < 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="offset must be non-negative"
            )

        # Execute search
        results = await search_flow_versions(request)
        return results

    except HTTPException:
        # Re-raise HTTP exceptions as-is
        raise
    except ConnectionError as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Flow service is unavailable: {str(e)}"
        )
    except TimeoutError as e:
        raise HTTPException(
            status_code=status.HTTP_504_GATEWAY_TIMEOUT,
            detail=f"Flow service timeout: {str(e)}"
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Invalid data: {str(e)}"
        )
    except PermissionError as e:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Access denied: {str(e)}"
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to search versions: {str(e)}"
        )
