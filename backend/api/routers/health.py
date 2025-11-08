"""
Health check router for monitoring service connections.

This module provides endpoints to check the health and connectivity
of external services (Flow Production Tracking and SyncSketch).
"""

from fastapi import APIRouter, HTTPException
from backend.config import get_settings
from backend.models.schemas import HealthCheckResponse


router = APIRouter(prefix="/config")


@router.get("/status", response_model=HealthCheckResponse)
async def get_health_status():
    """
    Check the connection status of Flow Production Tracking and SyncSketch services.

    This endpoint attempts to initialize connections to both Flow Production Tracking
    and SyncSketch using the configured credentials. It returns the status of each
    service connection along with any error messages if connections fail.

    Returns:
        HealthCheckResponse: Object containing connection status for both services.
            - flow_connected: Boolean indicating Flow connection status
            - syncsketch_connected: Boolean indicating SyncSketch connection status
            - flow_error: Optional error message if Flow connection failed
            - syncsketch_error: Optional error message if SyncSketch connection failed

    Raises:
        HTTPException: 500 error if unable to load configuration settings
    """
    try:
        settings = get_settings()
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to load configuration settings: {str(e)}"
        )

    flow_connected = False
    flow_error = None
    syncsketch_connected = False
    syncsketch_error = None

    # Test Flow Production Tracking connection
    try:
        from shotgun_api3 import Shotgun

        sg = Shotgun(
            settings.flow_url,
            script_name=settings.flow_script_name,
            api_key=settings.flow_api_key
        )

        # Attempt a simple query to verify connection
        sg.find_one("Project", [])
        flow_connected = True

    except ImportError:
        flow_error = "shotgun_api3 package not installed"
    except Exception as e:
        flow_error = f"Connection failed: {str(e)}"

    # Test SyncSketch connection
    try:
        from syncsketch import SyncSketchAPI

        api = SyncSketchAPI(
            username=settings.syncsketch_username,
            api_key=settings.syncsketch_api_key
        )

        # Attempt to get account info to verify connection
        api.get_account()
        syncsketch_connected = True

    except ImportError:
        syncsketch_error = "syncsketch package not installed"
    except Exception as e:
        syncsketch_error = f"Connection failed: {str(e)}"

    return HealthCheckResponse(
        status="ok",
        flow_connected=flow_connected,
        syncsketch_connected=syncsketch_connected,
        flow_error=flow_error,
        syncsketch_error=syncsketch_error
    )
