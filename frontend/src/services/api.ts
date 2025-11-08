/**
 * API Client Service
 *
 * Provides a centralized HTTP client for all API communications using axios.
 * Includes type-safe functions for all backend endpoints with proper error handling.
 */

import axios, { AxiosInstance, AxiosError } from 'axios';

// ============================================================================
// Type Definitions
// ============================================================================

/**
 * Health check response
 */
export interface HealthCheckResponse {
  status: string;
  flow_connected: boolean;
  syncsketch_connected: boolean;
  flow_error?: string;
  syncsketch_error?: string;
}

/**
 * Flow project information
 */
export interface FlowProject {
  id: number;
  name: string;
  code: string;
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
  content: string;
  type: string;
}

/**
 * Flow version information
 */
export interface FlowVersion {
  id: number;
  code: string;
  sg_status_list?: string;
  entity?: FlowShot;
  sg_task?: FlowTask;
  sg_uploaded_movie?: string;
  image?: string;
  created_at?: string;
}

/**
 * Flow search filters
 */
export interface FlowSearchFilters {
  shot?: string;
  task?: string;
  status?: string;
  sequence?: string;
  date_from?: string;
  date_to?: string;
}

/**
 * Flow search request
 */
export interface FlowSearchRequest {
  project_id: number;
  filters?: FlowSearchFilters;
}

/**
 * Flow search response
 */
export interface FlowSearchResponse {
  versions: FlowVersion[];
  total_count: number;
}

/**
 * SyncSketch review item
 */
export interface SyncSketchItem {
  id: number;
  name: string;
  status?: string;
  thumbnailURL?: string;
  reviewsURL?: string;
}

/**
 * SyncSketch connect request
 */
export interface SyncSketchConnectRequest {
  url: string;
}

/**
 * SyncSketch connect response
 */
export interface SyncSketchConnectResponse {
  review_id: number;
  review_name: string;
  project_info?: Record<string, any>;
  current_items: SyncSketchItem[];
}

/**
 * Add version request
 */
export interface AddVersionRequest {
  review_id: number;
  version_id: number;
  video_url: string;
  metadata?: Record<string, any>;
}

/**
 * Add version response
 */
export interface AddVersionResponse {
  item_id: number;
  success: boolean;
  message?: string;
}

/**
 * Reorder items request
 */
export interface ReorderItemsRequest {
  review_id: number;
  item_ids_order: number[];
}

/**
 * Reorder items response
 */
export interface ReorderItemsResponse {
  success: boolean;
  message?: string;
}

/**
 * Quick action filter
 */
export interface QuickActionFilter {
  field: string;
  operator: string;
  value: any;
}

/**
 * Quick action sort configuration
 */
export interface QuickActionSort {
  field: string;
  direction: 'asc' | 'desc';
}

/**
 * Quick action definition
 */
export interface QuickAction {
  name: string;
  description: string;
  icon?: string;
  filters: QuickActionFilter[];
  sort?: QuickActionSort[];
  limit?: number;
}

/**
 * Quick actions list response
 */
export interface QuickActionsListResponse {
  quick_actions: QuickAction[];
}

/**
 * Quick action execute request
 */
export interface QuickActionExecuteRequest {
  action_name: string;
  selected_item: Record<string, any>;
  project_id: number;
}

/**
 * Quick action execute response
 */
export interface QuickActionExecuteResponse {
  versions: FlowVersion[];
  action_name: string;
  total_count: number;
}

/**
 * Standard error response
 */
export interface ErrorResponse {
  error: string;
  detail?: string;
  status_code?: number;
}

// ============================================================================
// Axios Instance Configuration
// ============================================================================

/**
 * Create and configure axios instance with base URL and default settings
 */
const apiClient: AxiosInstance = axios.create({
  baseURL: '/api',
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 30000, // 30 second timeout
});

/**
 * Response interceptor for error handling
 */
apiClient.interceptors.response.use(
  (response) => response,
  (error: AxiosError<ErrorResponse>) => {
    // Extract error message from response
    const errorMessage = error.response?.data?.detail
      || error.response?.data?.error
      || error.message
      || 'An unexpected error occurred';

    // Create enhanced error object
    const enhancedError = new Error(errorMessage);
    (enhancedError as any).status = error.response?.status;
    (enhancedError as any).originalError = error;

    return Promise.reject(enhancedError);
  }
);

// ============================================================================
// Health Check API
// ============================================================================

/**
 * Get system health status and service connectivity
 *
 * Checks the connection status of Flow Production Tracking and SyncSketch services.
 * Returns the status of each service connection along with any error messages.
 *
 * @returns {Promise<HealthCheckResponse>} Health status information
 * @throws {Error} If the health check request fails
 *
 * @example
 * ```typescript
 * const status = await getStatus();
 * console.log('Flow connected:', status.flow_connected);
 * console.log('SyncSketch connected:', status.syncsketch_connected);
 * ```
 */
export async function getStatus(): Promise<HealthCheckResponse> {
  const response = await apiClient.get<HealthCheckResponse>('/config/status');
  return response.data;
}

// ============================================================================
// SyncSketch API
// ============================================================================

/**
 * Connect to a SyncSketch review
 *
 * Establishes a connection to a SyncSketch review using the provided URL.
 * Retrieves review details and existing items.
 *
 * @param {string} url - SyncSketch review URL
 * @returns {Promise<SyncSketchConnectResponse>} Review information and current items
 * @throws {Error} If the connection fails or URL is invalid
 *
 * @example
 * ```typescript
 * const review = await connectToReview('https://syncsketch.com/sketch/12345');
 * console.log('Connected to review:', review.review_name);
 * console.log('Current items:', review.current_items.length);
 * ```
 */
export async function connectToReview(url: string): Promise<SyncSketchConnectResponse> {
  const response = await apiClient.post<SyncSketchConnectResponse>(
    '/syncsketch/connect',
    { url }
  );
  return response.data;
}

/**
 * Add a version to a SyncSketch review
 *
 * Uploads a new version/item to an existing SyncSketch review with metadata.
 *
 * @param {AddVersionRequest} data - Version data including review ID, version ID, video URL, and metadata
 * @returns {Promise<AddVersionResponse>} Created item details
 * @throws {Error} If adding the version fails or parameters are invalid
 *
 * @example
 * ```typescript
 * const result = await addVersion({
 *   review_id: 12345,
 *   version_id: 67890,
 *   video_url: 'https://example.com/video.mp4',
 *   metadata: { shot: 'SH010', task: 'FX' }
 * });
 * console.log('Created item ID:', result.item_id);
 * ```
 */
export async function addVersion(data: AddVersionRequest): Promise<AddVersionResponse> {
  const response = await apiClient.post<AddVersionResponse>(
    '/syncsketch/add-version',
    data
  );
  return response.data;
}

/**
 * Remove a version from a SyncSketch review
 *
 * Deletes an item/version from a SyncSketch review by its ID.
 *
 * @param {number} itemId - ID of the item to remove
 * @returns {Promise<void>} Promise that resolves when the item is removed
 * @throws {Error} If removal fails or item is not found
 *
 * @example
 * ```typescript
 * await removeVersion(98765);
 * console.log('Version removed successfully');
 * ```
 */
export async function removeVersion(itemId: number): Promise<void> {
  await apiClient.delete(`/syncsketch/remove-version/${itemId}`);
}

/**
 * Reorder items in a SyncSketch review
 *
 * Updates the order of items/versions within a SyncSketch review.
 *
 * @param {ReorderItemsRequest} data - Review ID and new item order
 * @returns {Promise<ReorderItemsResponse>} Result of reordering operation
 * @throws {Error} If reordering fails or parameters are invalid
 *
 * @example
 * ```typescript
 * const result = await reorderItems({
 *   review_id: 12345,
 *   item_ids_order: [101, 102, 103, 104]
 * });
 * console.log('Reorder success:', result.success);
 * ```
 */
export async function reorderItems(data: ReorderItemsRequest): Promise<ReorderItemsResponse> {
  const response = await apiClient.put<ReorderItemsResponse>(
    '/syncsketch/reorder',
    data
  );
  return response.data;
}

// ============================================================================
// Flow Production Tracking API
// ============================================================================

/**
 * Get all Flow projects
 *
 * Retrieves a list of all available projects from Flow Production Tracking.
 *
 * @returns {Promise<FlowProject[]>} List of all projects
 * @throws {Error} If Flow service is unavailable or request fails
 *
 * @example
 * ```typescript
 * const projects = await getProjects();
 * projects.forEach(project => {
 *   console.log(`${project.code}: ${project.name}`);
 * });
 * ```
 */
export async function getProjects(): Promise<FlowProject[]> {
  const response = await apiClient.get<FlowProject[]>('/flow/projects');
  return response.data;
}

/**
 * Search Flow versions with filters
 *
 * Searches for Flow versions within a project with optional filters for shot,
 * task, status, sequence, and date range.
 *
 * @param {FlowSearchRequest} request - Search parameters including project ID and filters
 * @returns {Promise<FlowSearchResponse>} Search results with matching versions
 * @throws {Error} If search fails or parameters are invalid
 *
 * @example
 * ```typescript
 * const results = await searchVersions({
 *   project_id: 100,
 *   filters: {
 *     shot: 'SH010',
 *     task: 'FX',
 *     status: 'apr'
 *   }
 * });
 * console.log(`Found ${results.total_count} versions`);
 * ```
 */
export async function searchVersions(request: FlowSearchRequest): Promise<FlowSearchResponse> {
  const response = await apiClient.post<FlowSearchResponse>(
    '/flow/search',
    request
  );
  return response.data;
}

// ============================================================================
// Quick Actions API
// ============================================================================

/**
 * Get all available quick actions
 *
 * Retrieves the list of all available quick actions that can be executed.
 * Each action contains filters, sorting configuration, and metadata.
 *
 * @returns {Promise<QuickAction[]>} List of available quick actions
 * @throws {Error} If request fails
 *
 * @example
 * ```typescript
 * const actions = await getQuickActions();
 * actions.forEach(action => {
 *   console.log(`${action.name}: ${action.description}`);
 * });
 * ```
 */
export async function getQuickActions(): Promise<QuickAction[]> {
  const response = await apiClient.get<QuickActionsListResponse>('/quick-actions/list');
  return response.data.quick_actions;
}

/**
 * Execute a quick action
 *
 * Executes a specific quick action with the provided context and parameters.
 * Returns versions matching the action's filters and configuration.
 *
 * @param {QuickActionExecuteRequest} request - Action execution request with action name, selected item, and project ID
 * @returns {Promise<QuickActionExecuteResponse>} Execution results with matching versions
 * @throws {Error} If action doesn't exist, parameters are invalid, or execution fails
 *
 * @example
 * ```typescript
 * const result = await executeQuickAction({
 *   action_name: 'Other departments (same shot)',
 *   selected_item: {
 *     version_id: 12345,
 *     shot: { id: 789, code: 'SH010' },
 *     task: { id: 456, content: 'FX' }
 *   },
 *   project_id: 100
 * });
 * console.log(`Found ${result.total_count} versions for ${result.action_name}`);
 * ```
 */
export async function executeQuickAction(request: QuickActionExecuteRequest): Promise<QuickActionExecuteResponse> {
  const response = await apiClient.post<QuickActionExecuteResponse>(
    '/quick-actions/execute',
    request
  );
  return response.data;
}

// ============================================================================
// Export configured axios instance for advanced usage
// ============================================================================

export default apiClient;
