"""
Quick Actions Router

This module provides API endpoints for managing and executing quick actions.
Quick actions allow users to perform common tasks with a single click or command.
"""

from typing import List
from fastapi import APIRouter, HTTPException, status
from fastapi.responses import JSONResponse

from backend.services.quick_actions_service import (
    get_available_quick_actions,
    execute_quick_action,
)
from backend.models.schemas import (
    QuickAction,
    QuickActionExecuteRequest,
    QuickActionExecuteResponse,
)


# Create router with prefix and tags
router = APIRouter(
    prefix="/quick-actions",
    tags=["quick-actions"],
)


@router.get(
    "/list",
    response_model=List[QuickAction],
    summary="List all available quick actions",
    description="Retrieve a list of all available quick actions that can be executed by the user.",
    responses={
        200: {
            "description": "Successfully retrieved list of quick actions",
            "model": List[QuickAction],
        },
        500: {
            "description": "Internal server error",
            "content": {
                "application/json": {
                    "example": {"detail": "Failed to retrieve quick actions"}
                }
            },
        },
    },
)
async def list_quick_actions() -> List[QuickAction]:
    """
    List all available quick actions.

    Returns:
        List[QuickAction]: A list of all available quick actions with their
            metadata including name, description, icon, and filters.

    Raises:
        HTTPException: If there's an error retrieving the quick actions.
    """
    try:
        quick_actions = await get_available_quick_actions()
        return quick_actions
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve quick actions: {str(e)}",
        )


@router.post(
    "/execute",
    response_model=QuickActionExecuteResponse,
    summary="Execute a quick action",
    description="Execute a specific quick action with the provided context and parameters.",
    responses={
        200: {
            "description": "Quick action executed successfully",
            "model": QuickActionExecuteResponse,
        },
        400: {
            "description": "Bad request - Invalid action ID or parameters",
            "content": {
                "application/json": {
                    "example": {"detail": "Invalid action ID or missing required parameters"}
                }
            },
        },
        404: {
            "description": "Quick action not found",
            "content": {
                "application/json": {
                    "example": {"detail": "Quick action with ID 'xyz' not found"}
                }
            },
        },
        500: {
            "description": "Internal server error during execution",
            "content": {
                "application/json": {
                    "example": {"detail": "Failed to execute quick action"}
                }
            },
        },
    },
)
async def execute_action(
    request: QuickActionExecuteRequest,
) -> QuickActionExecuteResponse:
    """
    Execute a quick action with the provided context.

    Args:
        request (QuickActionExecuteRequest): The request containing:
            - action_id: The ID of the quick action to execute
            - context: Optional context data for the action execution
            - parameters: Optional parameters specific to the action

    Returns:
        QuickActionExecuteResponse: The result of the quick action execution including:
            - success: Whether the execution was successful
            - message: A human-readable message about the execution
            - data: Any additional data returned by the action
            - action_id: The ID of the executed action

    Raises:
        HTTPException: If the action doesn't exist, parameters are invalid,
            or execution fails.
    """
    try:
        # Validate that the action exists before attempting execution
        available_actions = await get_available_quick_actions()
        action_ids = [action.id for action in available_actions]

        if request.action_id not in action_ids:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Quick action with ID '{request.action_id}' not found. "
                       f"Available actions: {', '.join(action_ids)}",
            )

        # Execute the quick action
        result = await execute_quick_action(
            action_id=request.action_id,
            context=request.context,
            parameters=request.parameters,
        )

        return result

    except HTTPException:
        # Re-raise HTTP exceptions as-is
        raise

    except ValueError as e:
        # Handle validation errors from the service
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid request parameters: {str(e)}",
        )

    except KeyError as e:
        # Handle missing required parameters
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Missing required parameter: {str(e)}",
        )

    except PermissionError as e:
        # Handle permission errors
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Permission denied: {str(e)}",
        )

    except Exception as e:
        # Handle any other unexpected errors
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to execute quick action '{request.action_id}': {str(e)}",
        )
