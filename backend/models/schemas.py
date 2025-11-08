"""Pydantic schemas for API request/response models."""
from typing import Optional, Any
from datetime import datetime
from pydantic import BaseModel, Field, HttpUrl


# ============================================================================
# Configuration & Health Check Schemas
# ============================================================================

class HealthCheckResponse(BaseModel):
    """Health check response."""
    status: str
    flow_connected: bool
    syncsketch_connected: bool


# ============================================================================
# Flow Production Tracking Schemas
# ============================================================================

class FlowProject(BaseModel):
    """Flow project information."""
    id: int
    name: str
    code: Optional[str] = Field(None, description="Project code/short name")


class FlowProjectsResponse(BaseModel):
    """Response with list of Flow projects."""
    projects: list[FlowProject]


class FlowShot(BaseModel):
    """Flow shot information."""
    id: int
    code: str
    type: str = "Shot"


class FlowTask(BaseModel):
    """Flow task information."""
    id: int
    content: str = Field(..., description="Task name")
    type: str = "Task"


class FlowVersion(BaseModel):
    """Flow version information."""
    id: int
    code: str = Field(..., description="Version name")
    sg_status_list: Optional[str] = Field(None, description="Status (e.g., 'apr', 'rev', 'fin')")
    entity: Optional[FlowShot] = Field(None, description="Associated shot")
    sg_task: Optional[FlowTask] = Field(None, description="Associated task")
    sg_uploaded_movie: Optional[str] = Field(None, description="URL to uploaded movie file")
    image: Optional[str] = Field(None, description="URL to thumbnail image")
    created_at: Optional[datetime] = Field(None, description="Creation date")

    class Config:
        json_schema_extra = {
            "example": {
                "id": 12345,
                "code": "SH010_FX_v003",
                "sg_status_list": "apr",
                "entity": {"id": 789, "code": "SH010", "type": "Shot"},
                "sg_task": {"id": 456, "content": "FX", "type": "Task"},
                "sg_uploaded_movie": "https://example.com/video.mp4",
                "image": "https://example.com/thumb.jpg",
                "created_at": "2024-01-15T10:30:00Z"
            }
        }


class FlowSearchFilters(BaseModel):
    """Filters for searching Flow versions."""
    shot: Optional[str] = Field(None, description="Shot code")
    task: Optional[str] = Field(None, description="Task/department name")
    status: Optional[str] = Field(None, description="Status code")
    sequence: Optional[str] = Field(None, description="Sequence code")
    date_from: Optional[datetime] = Field(None, description="Created after this date")
    date_to: Optional[datetime] = Field(None, description="Created before this date")


class FlowSearchRequest(BaseModel):
    """Request to search Flow versions."""
    project_id: int
    filters: FlowSearchFilters = Field(default_factory=FlowSearchFilters)


class FlowSearchResponse(BaseModel):
    """Response with Flow version search results."""
    versions: list[FlowVersion]
    total_count: int = Field(..., description="Total number of results")


# ============================================================================
# SyncSketch Schemas
# ============================================================================

class SyncSketchItem(BaseModel):
    """SyncSketch review item (version)."""
    id: int
    name: str
    status: Optional[str] = None
    thumbnail_url: Optional[str] = Field(None, alias="thumbnailURL")
    reviews_url: Optional[str] = Field(None, alias="reviewsURL")

    class Config:
        populate_by_name = True


class SyncSketchReviewInfo(BaseModel):
    """SyncSketch review information."""
    review_id: int
    review_name: str
    project_id: Optional[int] = None
    project_name: Optional[str] = None


class SyncSketchConnectRequest(BaseModel):
    """Request to connect to a SyncSketch review."""
    url: str = Field(..., description="SyncSketch review URL")

    class Config:
        json_schema_extra = {
            "example": {
                "url": "https://syncsketch.com/sketch/12345"
            }
        }


class SyncSketchConnectResponse(BaseModel):
    """Response after connecting to a SyncSketch review."""
    review_id: int
    review_name: str
    project_info: Optional[dict[str, Any]] = None
    current_items: list[SyncSketchItem]


class AddVersionRequest(BaseModel):
    """Request to add a version to SyncSketch review."""
    review_id: int
    version_id: int = Field(..., description="Flow version ID")
    video_url: str = Field(..., description="URL to video file")
    metadata: Optional[dict[str, Any]] = Field(None, description="Additional metadata")

    class Config:
        json_schema_extra = {
            "example": {
                "review_id": 12345,
                "version_id": 67890,
                "video_url": "https://example.com/video.mp4",
                "metadata": {"shot": "SH010", "task": "FX"}
            }
        }


class AddVersionResponse(BaseModel):
    """Response after adding a version."""
    item_id: int
    success: bool
    message: Optional[str] = None


class ReorderItemsRequest(BaseModel):
    """Request to reorder items in a review."""
    review_id: int
    item_ids_order: list[int] = Field(..., description="List of item IDs in desired order")


class ReorderItemsResponse(BaseModel):
    """Response after reordering items."""
    success: bool
    message: Optional[str] = None


# ============================================================================
# Quick Actions Schemas
# ============================================================================

class QuickActionFilter(BaseModel):
    """A single filter in a quick action."""
    field: str
    operator: str
    value: Any


class QuickActionSort(BaseModel):
    """Sort configuration for quick action."""
    field: str
    direction: str = Field(..., pattern="^(asc|desc)$")


class QuickAction(BaseModel):
    """Quick action definition."""
    name: str
    description: str
    icon: Optional[str] = None
    filters: list[QuickActionFilter]
    sort: Optional[list[QuickActionSort]] = None
    limit: Optional[int] = None


class QuickActionsListResponse(BaseModel):
    """Response with list of available quick actions."""
    quick_actions: list[QuickAction]


class QuickActionExecuteRequest(BaseModel):
    """Request to execute a quick action."""
    action_name: str
    selected_item: dict[str, Any] = Field(
        ...,
        description="Selected item metadata (version_id, shot, task, etc.)"
    )
    project_id: int = Field(..., description="Flow project ID for query context")

    class Config:
        json_schema_extra = {
            "example": {
                "action_name": "Other departments (same shot)",
                "selected_item": {
                    "version_id": 12345,
                    "shot": {"id": 789, "code": "SH010"},
                    "task": {"id": 456, "content": "FX"}
                },
                "project_id": 100
            }
        }


class QuickActionExecuteResponse(BaseModel):
    """Response from executing a quick action."""
    versions: list[FlowVersion]
    action_name: str
    total_count: int


# ============================================================================
# Error Response Schema
# ============================================================================

class ErrorResponse(BaseModel):
    """Standard error response."""
    error: str
    detail: Optional[str] = None
    status_code: int = 500
