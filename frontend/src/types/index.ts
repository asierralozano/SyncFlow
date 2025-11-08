/**
 * TypeScript type definitions for SyncFlow API
 * These types match the Pydantic schemas from backend/models/schemas.py
 */

// ============================================================================
// Configuration & Health Check Types
// ============================================================================

/**
 * Health check response showing connection status for Flow and SyncSketch
 */
export interface HealthCheckResponse {
  status: string;
  flow_connected: boolean;
  syncsketch_connected: boolean;
}

// ============================================================================
// Flow Production Tracking Types
// ============================================================================

/**
 * Flow project information
 */
export interface FlowProject {
  id: number;
  name: string;
  /** Project code/short name */
  code: string;
}

/**
 * Response containing list of Flow projects
 */
export interface FlowProjectsResponse {
  projects: FlowProject[];
}

/**
 * Flow shot information
 */
export interface FlowShot {
  id: number;
  code: string;
  type: string;
}

/**
 * Flow task information
 */
export interface FlowTask {
  id: number;
  /** Task name */
  content: string;
  type: string;
}

/**
 * Flow version information with associated shot, task, and media
 */
export interface FlowVersion {
  id: number;
  /** Version name */
  code: string;
  /** Status (e.g., 'apr', 'rev', 'fin') */
  sg_status_list?: string | null;
  /** Associated shot */
  entity?: FlowShot | null;
  /** Associated task */
  sg_task?: FlowTask | null;
  /** URL to uploaded movie file */
  sg_uploaded_movie?: string | null;
  /** URL to thumbnail image */
  image?: string | null;
  /** Creation date */
  created_at?: string | null;
}

/**
 * Filters for searching Flow versions
 */
export interface FlowSearchFilters {
  /** Shot code */
  shot?: string | null;
  /** Task/department name */
  task?: string | null;
  /** Status code */
  status?: string | null;
  /** Sequence code */
  sequence?: string | null;
  /** Created after this date */
  date_from?: string | null;
  /** Created before this date */
  date_to?: string | null;
}

/**
 * Request to search Flow versions
 */
export interface FlowSearchRequest {
  project_id: number;
  filters?: FlowSearchFilters;
}

/**
 * Response with Flow version search results
 */
export interface FlowSearchResponse {
  versions: FlowVersion[];
  /** Total number of results */
  total_count: number;
}

// ============================================================================
// SyncSketch Types
// ============================================================================

/**
 * SyncSketch review item (version)
 */
export interface SyncSketchItem {
  id: number;
  name: string;
  status?: string | null;
  /** Thumbnail URL */
  thumbnailURL?: string | null;
  /** Reviews URL */
  reviewsURL?: string | null;
}

/**
 * SyncSketch review information
 */
export interface SyncSketchReviewInfo {
  review_id: number;
  review_name: string;
  project_id?: number | null;
  project_name?: string | null;
}

/**
 * Request to connect to a SyncSketch review
 */
export interface SyncSketchConnectRequest {
  /** SyncSketch review URL */
  url: string;
}

/**
 * Response after connecting to a SyncSketch review
 */
export interface SyncSketchConnectResponse {
  review_id: number;
  review_name: string;
  project_info?: Record<string, any> | null;
  current_items: SyncSketchItem[];
}

/**
 * Request to add a version to SyncSketch review
 */
export interface AddVersionRequest {
  review_id: number;
  /** Flow version ID */
  version_id: number;
  /** URL to video file */
  video_url: string;
  /** Additional metadata */
  metadata?: Record<string, any> | null;
}

/**
 * Response after adding a version
 */
export interface AddVersionResponse {
  item_id: number;
  success: boolean;
  message?: string | null;
}

/**
 * Request to reorder items in a review
 */
export interface ReorderItemsRequest {
  review_id: number;
  /** List of item IDs in desired order */
  item_ids_order: number[];
}

/**
 * Response after reordering items
 */
export interface ReorderItemsResponse {
  success: boolean;
  message?: string | null;
}

// ============================================================================
// Quick Actions Types
// ============================================================================

/**
 * A single filter in a quick action
 */
export interface QuickActionFilter {
  field: string;
  operator: string;
  value: any;
}

/**
 * Sort configuration for quick action
 */
export interface QuickActionSort {
  field: string;
  /** Sort direction: 'asc' or 'desc' */
  direction: 'asc' | 'desc';
}

/**
 * Quick action definition
 */
export interface QuickAction {
  name: string;
  description: string;
  icon?: string | null;
  filters: QuickActionFilter[];
  sort?: QuickActionSort[] | null;
  limit?: number | null;
}

/**
 * Response with list of available quick actions
 */
export interface QuickActionsListResponse {
  quick_actions: QuickAction[];
}

/**
 * Request to execute a quick action
 */
export interface QuickActionExecuteRequest {
  action_name: string;
  /** Selected item metadata (version_id, shot, task, etc.) */
  selected_item: Record<string, any>;
  /** Flow project ID for query context */
  project_id: number;
}

/**
 * Response from executing a quick action
 */
export interface QuickActionExecuteResponse {
  versions: FlowVersion[];
  action_name: string;
  total_count: number;
}

// ============================================================================
// Error Response Type
// ============================================================================

/**
 * Standard error response
 */
export interface ErrorResponse {
  error: string;
  detail?: string | null;
  status_code: number;
}
